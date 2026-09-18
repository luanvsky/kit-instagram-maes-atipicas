#!/usr/bin/env python3
"""Inventário e vigilância de dados pessoais no repositório.

Compara o que existe hoje no repositório com a linha de base versionada em
`manifest/inventario-pii.json` e reprova quando aparece dado pessoal NOVO ou
quando aparece algo de categoria crítica.

Por que comparar com uma linha de base em vez de simplesmente proibir
--------------------------------------------------------------------
Este projeto não pode ter zero dado pessoal: ele divulga um serviço, então o
nome e o telefone da titular precisam estar nas peças. Proibir tudo produziria
um verificador permanentemente vermelho, e verificador permanentemente vermelho
é verificador desligado.

O que interessa é o DELTA. Nome e telefone já conhecidos são operação normal.
Um CPF, um e-mail ou o nome de uma terceira pessoa que surgiram num commit são
incidente — e é isso que este script pega, apontando arquivo e linha.

Uso
---
    python scripts/verificar_pii.py                    # verifica contra a linha de base
    python scripts/verificar_pii.py --atualizar        # regrava a linha de base
    python scripts/verificar_pii.py --json             # saída para auditoria

Códigos de saída
----------------
    0  nenhum dado novo e nenhum dado crítico
    1  dado crítico presente e/ou valor novo não inventariado
    2  erro de configuração
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from dataclasses import asdict, dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONFIG_PADRAO = RAIZ / "quality" / "pii.toml"
LINHA_DE_BASE = RAIZ / "manifest" / "inventario-pii.json"

SAIDA_OK = 0
SAIDA_INCIDENTE = 1
SAIDA_CONFIG = 2


@dataclass(frozen=True)
class Ocorrencia:
    """Um casamento de padrão de dado pessoal em um arquivo do repositório."""

    categoria: str
    id: str
    arquivo: str
    linha: int
    valor: str


def carregar_config(caminho: Path) -> dict:
    if not caminho.exists():
        raise SystemExit(f"[erro] config não encontrada: {caminho}")
    with caminho.open("rb") as fh:
        return tomllib.load(fh)


def compilar(padroes: list[dict], rotulo: str) -> list[dict]:
    compilados = []
    for item in padroes:
        try:
            compilados.append({**item, "regex": re.compile(item["regex"])})
        except re.error as exc:
            raise SystemExit(f"[erro] regex inválida em {rotulo} ({item.get('id')}): {exc}") from exc
    return compilados


def arquivos_do_escopo(raiz: Path, cfg: dict) -> list[Path]:
    extensoes = {e.lower() for e in cfg["varredura"]["extensoes"]}
    ignorar_dir = set(cfg["varredura"]["ignorar_diretorios"])
    ignorar_arq = {p.replace("\\", "/") for p in cfg["varredura"]["ignorar_arquivos"]}

    encontrados: list[Path] = []
    for caminho in sorted(raiz.rglob("*")):
        if not caminho.is_file() or caminho.suffix.lower() not in extensoes:
            continue
        relativo = caminho.relative_to(raiz)
        if any(parte in ignorar_dir for parte in relativo.parts[:-1]):
            continue
        if relativo.as_posix() in ignorar_arq:
            continue
        encontrados.append(caminho)
    return encontrados


def varrer(raiz: Path, cfg: dict, padroes: list[dict], ruidos: list[dict]) -> list[Ocorrencia]:
    ocorrencias: list[Ocorrencia] = []
    for caminho in arquivos_do_escopo(raiz, cfg):
        relativo = caminho.relative_to(raiz).as_posix()
        try:
            linhas = caminho.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue  # arquivo binário disfarçado de texto: fora do escopo
        for indice, linha in enumerate(linhas):
            if any(r["regex"].search(linha) for r in ruidos):
                continue
            for padrao in padroes:
                for casamento in padrao["regex"].finditer(linha):
                    ocorrencias.append(
                        Ocorrencia(
                            categoria=padrao["categoria"],
                            id=padrao["id"],
                            arquivo=relativo,
                            linha=indice + 1,
                            valor=casamento.group(0).strip(),
                        )
                    )
    return ocorrencias


def resumir(ocorrencias: list[Ocorrencia]) -> dict[str, dict[str, int]]:
    resumo: dict[str, dict[str, int]] = {}
    for oc in ocorrencias:
        resumo.setdefault(oc.id, {})
        resumo[oc.id][oc.valor] = resumo[oc.id].get(oc.valor, 0) + 1
    return {chave: dict(sorted(valores.items())) for chave, valores in sorted(resumo.items())}


def carregar_linha_de_base(caminho: Path) -> dict[str, dict[str, int]]:
    if not caminho.exists():
        return {}
    with caminho.open(encoding="utf-8") as fh:
        return json.load(fh).get("valores", {})


def imprimir_texto(ocorrencias: list[Ocorrencia], novos: list[tuple[str, str]], base_ausente: bool) -> None:
    print("=" * 78)
    print("GOVERNANÇA DE DADOS — inventário de dados pessoais")
    print("=" * 78)

    resumo = resumir(ocorrencias)
    print(f"\nPadrões com ocorrência: {len(resumo)}")
    for padrao_id, valores in resumo.items():
        total = sum(valores.values())
        print(f"\n  {padrao_id}  ({total} ocorrência(s), {len(valores)} valor(es) distinto(s))")
        for valor, quantidade in list(valores.items())[:8]:
            print(f"      {quantidade:4d}x  {valor}")
        if len(valores) > 8:
            print(f"      … e mais {len(valores) - 8} valor(es)")

    criticos = [oc for oc in ocorrencias if oc.categoria == "critico"]
    if criticos:
        print(f"\nDADO CRÍTICO ENCONTRADO: {len(criticos)}")
        for oc in criticos:
            print(f"  {oc.arquivo}:{oc.linha}  [{oc.id}]  {oc.valor}")

    if base_ausente:
        print("\n[aviso] linha de base inexistente: rode --atualizar para criá-la.")
    elif novos:
        print(f"\nVALORES NÃO INVENTARIADOS: {len(novos)}")
        for padrao_id, valor in novos:
            print(f"  [{padrao_id}]  {valor}")
        print("  Se for legítimo, registre em quality/pii.toml e rode --atualizar.")

    if not criticos and not novos and not base_ausente:
        print("\nNenhum dado pessoal novo e nenhum dado crítico. Inventário estável.")

    print("\n" + "-" * 78)
    print(f"resumo: {len(ocorrencias)} ocorrência(s) · {len(criticos)} crítica(s) · {len(novos)} nova(s)")
    print("-" * 78)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inventaria e vigia dados pessoais no repositório.")
    parser.add_argument("--config", type=Path, default=CONFIG_PADRAO)
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    parser.add_argument("--linha-de-base", type=Path, default=LINHA_DE_BASE)
    parser.add_argument("--atualizar", action="store_true", help="regrava a linha de base")
    parser.add_argument("--json", action="store_true", help="saída em JSON")
    args = parser.parse_args(argv)

    cfg = carregar_config(args.config)
    padroes = compilar(cfg["padroes"], "quality/pii.toml")
    ruidos = compilar(cfg.get("ruido", []), "quality/pii.toml")
    ocorrencias = varrer(args.raiz, cfg, padroes, ruidos)

    critico_presente = any(oc.categoria == "critico" for oc in ocorrencias)
    base = carregar_linha_de_base(args.linha_de_base)
    resumo = resumir(ocorrencias)
    base_ausente = not base
    novos = [
        (padrao_id, valor)
        for padrao_id, valores in resumo.items()
        for valor in valores
        if valor not in base.get(padrao_id, {})
    ]

    if args.atualizar:
        args.linha_de_base.parent.mkdir(parents=True, exist_ok=True)
        with args.linha_de_base.open("w", encoding="utf-8", newline="\n") as fh:
            json.dump(
                {
                    "gerado_por": "scripts/verificar_pii.py",
                    "versao_da_politica": cfg.get("meta", {}).get("versao"),
                    "observacao": "Linha de base de dados pessoais. Valor novo = revisar antes de aceitar.",
                    "valores": resumo,
                },
                fh,
                ensure_ascii=False,
                indent=2,
            )
            fh.write("\n")
        print(f"linha de base atualizada: {args.linha_de_base.relative_to(args.raiz).as_posix()}")
        # Dado crítico continua reprovando mesmo ao atualizar a linha de base:
        # a linha de base descreve o esperado, não legitima o que é proibido.
        return SAIDA_INCIDENTE if critico_presente else SAIDA_OK

    if args.json:
        print(
            json.dumps(
                {
                    "resumo": resumo,
                    "ocorrencias": [asdict(oc) for oc in ocorrencias],
                    "valores_novos": [{"padrao": p, "valor": v} for p, v in novos],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        imprimir_texto(ocorrencias, novos, base_ausente)

    return SAIDA_INCIDENTE if (critico_presente or novos) else SAIDA_OK


if __name__ == "__main__":
    sys.exit(main())
