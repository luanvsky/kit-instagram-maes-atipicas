#!/usr/bin/env python3
"""Verificador de salvaguardas editoriais do kit.

Lê as regras de `quality/guardrails.toml` e varre o material publicável do
projeto procurando termos proibidos, ausência de termos obrigatórios e uso
indevido de dados de terceiros.

Por que isto existe
-------------------
As regras do projeto (não escrever "Psicóloga", não prometer cura, não nomear
paciente) são fáceis de enunciar e fáceis de violar numa terça-feira à noite,
às pressas, num texto de Instagram. Regra que depende de memória não é
salvaguarda. Aqui ela é executável e roda no CI.

O verificador distingue três situações, e a distinção é o ponto principal:

  1. VIOLAÇÃO  — o termo aparece afirmado. Reprova o build (exit 1).
  2. NEGADO    — o termo aparece para ser proibido ou negado, em contexto de
                 negação ("nunca escreva Psicóloga"). Não reprova.
  3. EXCEÇÃO   — o termo aparece num trecho explicitamente autorizado no
                 config, com justificativa escrita. Não reprova, mas é
                 reportado em toda execução para não virar esquecimento.

Uso
---
    python scripts/verificar_conteudo.py
    python scripts/verificar_conteudo.py --json
    python scripts/verificar_conteudo.py --verboso

Códigos de saída
----------------
    0  nenhuma violação bloqueante
    1  ao menos uma violação bloqueante
    2  erro de configuração (config inválida ou arquivo do escopo ausente)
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
CONFIG_PADRAO = RAIZ / "quality" / "guardrails.toml"

SAIDA_OK = 0
SAIDA_VIOLACAO = 1
SAIDA_CONFIG = 2


@dataclass(frozen=True)
class Achado:
    """Um termo proibido encontrado no material publicável."""

    arquivo: str
    linha: int
    regra: str
    severidade: str
    trecho: str
    motivo: str
    desfecho: str  # "afirmado" | "negado" | "excecao"


def carregar_config(caminho: Path) -> dict:
    if not caminho.exists():
        raise SystemExit(f"[erro] config não encontrada: {caminho}")
    with caminho.open("rb") as fh:
        cfg = tomllib.load(fh)
    for chave in ("varredura", "proibidos", "negacao"):
        if chave not in cfg:
            raise SystemExit(f"[erro] config sem a seção obrigatória [{chave}]")
    return cfg


def compilar_config(cfg: dict) -> dict:
    try:
        proibidos = [
            {
                "id": r["id"],
                "regex": re.compile(r["regex"]),
                "severidade": r.get("severidade", "bloqueante"),
                "motivo": r.get("motivo", "").strip(),
                # Regras sem atenuante (ex.: exposição de terceiro) não aceitam
                # contexto de negação como justificativa.
                "ignorar_negacao": bool(r.get("ignorar_negacao", False)),
            }
            for r in cfg["proibidos"]
        ]
        excecoes = [
            {
                "id": e["id"],
                "regex": re.compile(e["regex"]),
                "justificativa": e.get("justificativa", "").strip(),
            }
            for e in cfg.get("excecoes", [])
        ]
        marcadores = [re.compile(m) for m in cfg["negacao"]["marcadores"]]
    except re.error as exc:  # expressão regular inválida no config
        raise SystemExit(f"[erro] regex inválida em guardrails.toml: {exc}") from exc
    return {"proibidos": proibidos, "excecoes": excecoes, "marcadores": marcadores}


def trecho_de(linha: str, inicio: int, fim: int, margem: int = 48) -> str:
    a = max(0, inicio - margem)
    b = min(len(linha), fim + margem)
    prefixo = "…" if a > 0 else ""
    sufixo = "…" if b < len(linha) else ""
    return f"{prefixo}{linha[a:b].strip()}{sufixo}"


def classificar(linha: str, vizinhanca: str, regra: dict, regras: dict) -> tuple[str, dict | None]:
    """Decide se o achado é exceção autorizada, negação ou violação afirmada."""
    for exc in regras["excecoes"]:
        if exc["regex"].search(linha):
            return "excecao", exc
    if not regra["ignorar_negacao"]:
        for marcador in regras["marcadores"]:
            if marcador.search(vizinhanca):
                return "negado", None
    return "afirmado", None


def varrer(raiz: Path, cfg: dict, regras: dict) -> tuple[list[Achado], list[dict], list[str]]:
    escopo = cfg["varredura"]["escopo"]
    janela = int(cfg["negacao"].get("janela_linhas", 1))

    achados: list[Achado] = []
    ausentes: list[str] = []
    excecoes_aplicadas: dict[str, dict] = {}

    for relativo in escopo:
        caminho = raiz / relativo
        if not caminho.exists():
            ausentes.append(relativo)
            continue

        linhas = caminho.read_text(encoding="utf-8").splitlines()
        for indice, linha in enumerate(linhas):
            a = max(0, indice - janela)
            b = min(len(linhas), indice + janela + 1)
            vizinhanca = "\n".join(linhas[a:b])

            for regra in regras["proibidos"]:
                for casamento in regra["regex"].finditer(linha):
                    desfecho, excecao = classificar(linha, vizinhanca, regra, regras)
                    achados.append(
                        Achado(
                            arquivo=relativo,
                            linha=indice + 1,
                            regra=regra["id"],
                            severidade=regra["severidade"],
                            trecho=trecho_de(linha, casamento.start(), casamento.end()),
                            motivo=regra["motivo"],
                            desfecho=desfecho,
                        )
                    )
                    if excecao is not None:
                        excecoes_aplicadas[excecao["id"]] = excecao

    # Termos obrigatórios: a ausência é regressão silenciosa.
    for item in cfg.get("obrigatorios", []):
        caminho = raiz / item["arquivo"]
        if not caminho.exists():
            ausentes.append(item["arquivo"])
            continue
        texto = caminho.read_text(encoding="utf-8").lower()
        for termo in item["termos"]:
            if termo.lower() not in texto:
                achados.append(
                    Achado(
                        arquivo=item["arquivo"],
                        linha=0,
                        regra=f"obrigatorio:{termo}",
                        severidade="bloqueante",
                        trecho="(termo ausente no arquivo)",
                        motivo=item.get("motivo", "").strip(),
                        desfecho="afirmado",
                    )
                )
    return achados, list(excecoes_aplicadas.values()), ausentes


def imprimir_texto(achados: list[Achado], excecoes: list[dict], ausentes: list[str], verboso: bool) -> None:
    violacoes = [a for a in achados if a.desfecho == "afirmado" and a.severidade == "bloqueante"]
    negados = [a for a in achados if a.desfecho == "negado"]
    exceto = [a for a in achados if a.desfecho == "excecao"]
    informativos = [a for a in achados if a.desfecho == "afirmado" and a.severidade != "bloqueante"]

    print("=" * 78)
    print("SALVAGUARDAS EDITORIAIS — verificação de conteúdo publicável")
    print("=" * 78)

    if ausentes:
        print("\n[erro] arquivos do escopo não encontrados:")
        for nome in ausentes:
            print(f"  - {nome}")
        print("  Renomeou algum arquivo? Atualize [varredura].escopo em quality/guardrails.toml.")

    if negados and (verboso or violacoes):
        print(f"\nContextos de negação reconhecidos: {len(negados)}")
        if verboso:
            for a in negados:
                print(f"  ok  {a.arquivo}:{a.linha}  [{a.regra}]  {a.trecho}")

    if exceto:
        print(f"\nExceções aplicadas: {len(exceto)}  (revise antes de publicar)")
        for a in exceto:
            print(f"  …   {a.arquivo}:{a.linha}  [{a.regra}]  {a.trecho}")
        for e in excecoes:
            print(f"      justificativa ({e['id']}): {e['justificativa']}")

    for a in informativos:
        print(f"\n  aviso  {a.arquivo}:{a.linha}  [{a.regra}]  {a.trecho}")

    if violacoes:
        print(f"\nVIOLAÇÕES BLOQUEANTES: {len(violacoes)}")
        for a in violacoes:
            print(f"\n  {a.arquivo}:{a.linha}  regra={a.regra}")
            print(f"    trecho: {a.trecho}")
            print(f"    motivo: {a.motivo}")
    else:
        print("\nNenhuma violação bloqueante. Material publicável em conformidade.")

    print("\n" + "-" * 78)
    print(
        f"resumo: {len(violacoes)} violação(ões) · "
        f"{len(negados)} negação(ões) · {len(exceto)} exceção(ões) aplicada(s)"
    )
    print("-" * 78)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verifica as salvaguardas editoriais do material publicável.",
    )
    parser.add_argument("--config", type=Path, default=CONFIG_PADRAO, help="caminho do guardrails.toml")
    parser.add_argument("--raiz", type=Path, default=RAIZ, help="raiz do projeto a varrer")
    parser.add_argument("--json", action="store_true", help="saída em JSON (para CI e auditoria)")
    parser.add_argument("--verboso", action="store_true", help="mostra também os contextos de negação")
    args = parser.parse_args(argv)

    cfg = carregar_config(args.config)
    regras = compilar_config(cfg)
    achados, excecoes, ausentes = varrer(args.raiz, cfg, regras)

    if args.json:
        print(
            json.dumps(
                {
                    "versao_regras": cfg.get("meta", {}).get("versao"),
                    "arquivos_ausentes": ausentes,
                    "achados": [asdict(a) for a in achados],
                    "excecoes_aplicadas": excecoes,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        imprimir_texto(achados, excecoes, ausentes, args.verboso)

    if ausentes:
        return SAIDA_CONFIG
    bloqueantes = [a for a in achados if a.desfecho == "afirmado" and a.severidade == "bloqueante"]
    return SAIDA_VIOLACAO if bloqueantes else SAIDA_OK


if __name__ == "__main__":
    sys.exit(main())
