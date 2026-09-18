#!/usr/bin/env python3
"""Gera e verifica o manifesto SHA-256 dos artefatos do projeto.

O que é um manifesto e por que ele existe aqui
----------------------------------------------
O material deste repositório tem duas características que, juntas, criam um
problema de auditoria clássico: as peças são publicadas em uma rede social (onde
a versão publicada não é versionada por ninguém) e são geradas por script (onde
o mesmo comando, em outro momento, pode produzir outro resultado).

O manifesto responde a uma pergunta simples e difícil: *este arquivo é o mesmo
que foi aprovado?* Ele registra o hash de cada artefato, e um hash agregado — a
"impressão digital" do conjunto. Qualquer alteração de um byte em qualquer peça
muda a impressão digital do conjunto.

Isso não é sobre segurança de rede: é sobre integridade verificável. É o mesmo
raciocínio que se aplica a trilhas de auditoria em contabilidade pública — não
basta declarar; é preciso poder recomputar.

Formatos produzidos
-------------------
    manifest/artefatos.sha256   formato portátil, verificável com `sha256sum -c`
    manifest/artefatos.json     metadados + hash raiz (auditoria legível)

Uso
---
    python scripts/gerar_manifesto.py              # gera/atualiza o manifesto
    python scripts/gerar_manifesto.py --verificar  # reprova se houver divergência
    python scripts/gerar_manifesto.py --json       # saída legível por máquina

Códigos de saída
----------------
    0  manifesto gerado, ou conjuntos idênticos na verificação
    1  divergência encontrada na verificação
    2  erro de configuração
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DIR_MANIFESTO = RAIZ / "manifest"
ARQ_TEXTO = DIR_MANIFESTO / "artefatos.sha256"
ARQ_JSON = DIR_MANIFESTO / "artefatos.json"

# Cobertura descrita em português para que a lista de inclusões seja auditável
# por quem não lê o código. Tudo fora daqui fica fora do manifesto de propósito.
COBERTURA = {
    "imagens": "Artes publicadas (PNG), uma por peça do ciclo de 21 dias.",
    "site": "Build publicado na Vercel, incluindo o material com noindex.",
    "documentos": "Agenda, kit base, posts e arquivo de entrada.",
    "codigo": "Scripts de geração e de verificação.",
    "politicas": "Políticas de conteúdo e de dados pessoais versionadas como código.",
}

IGNORAR_DIRETORIOS = {
    ".git",
    ".vercel",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "manifest",  # o manifesto não se inclui: seria autorreferente
}

EXTENSOES_IGNORADAS = {".pyc", ".pyo", ".log", ".tmp"}


@dataclass(frozen=True)
class Entrada:
    caminho: str
    sha256: str
    bytes: int


def arquivos_cobertos(raiz: Path) -> list[Path]:
    """Lista os arquivos do repositório que entram no manifesto, em ordem estável."""
    selecionados: list[Path] = []
    for caminho in sorted(raiz.rglob("*")):
        if not caminho.is_file():
            continue
        relativo = caminho.relative_to(raiz)
        if any(parte in IGNORAR_DIRETORIOS for parte in relativo.parts):
            continue
        if caminho.suffix.lower() in EXTENSOES_IGNORADAS:
            continue
        if caminho.name.startswith("~$") or " (conflito" in caminho.name:
            continue  # ruído de sincronização do OneDrive
        selecionados.append(caminho)
    return sorted(selecionados, key=lambda p: p.relative_to(raiz).as_posix())


def hash_de(caminho: Path) -> tuple[str, int]:
    digestor = hashlib.sha256()
    tamanho = 0
    with caminho.open("rb") as fh:
        for bloco in iter(lambda: fh.read(1 << 20), b""):
            digestor.update(bloco)
            tamanho += len(bloco)
    return digestor.hexdigest(), tamanho


# O manifesto é uma atestação byte a byte, então o fim de linha precisa ser
# canônico: um repositório clonado em Linux e outro em Windows têm que produzir o
# mesmo hash. `.gitattributes` garante isso no commit (LF no índice), mas um
# arquivo criado fora do Git — ou editado por um editor que grava CRLF — escapa.
# Em vez de relaxar a atestação para tolerar as duas formas, o verificador
# distingue a divergência de fim de linha da divergência de conteúdo e aponta o
# comando que corrige. Scripts que o Windows exige em CRLF (`.ps1`, `.bat`) ficam
# de fora: para eles o CRLF é a forma canônica.
EXTENSOES_CRLF = {".ps1", ".psm1", ".bat", ".cmd"}
EXTENSOES_BINARIAS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".pdf",
    ".zip",
    ".woff",
    ".woff2",
    ".ttf",
    ".pyc",
    ".pyo",
}


def hash_normalizado(caminho: Path) -> str | None:
    """Hash do conteúdo com o fim de linha na forma canônica da extensão.

    Serve para separar duas causas de divergência que o usuário precisa
    diagnosticar de formas diferentes: "editamos o arquivo de propósito" e
    "o arquivo foi gravado com outro fim de linha". Devolve `None` quando não é
    possível decidir (binário), e nesse caso a divergência é tratada como
    conteúdo — o lado conservador.
    """
    if caminho.suffix.lower() in EXTENSOES_BINARIAS:
        return None
    try:
        bruto = caminho.read_bytes()
    except OSError:
        return None
    if b"\x00" in bruto[:8192]:
        return None
    via_lf = bruto.replace(b"\r\n", b"\n")
    if caminho.suffix.lower() in EXTENSOES_CRLF:
        return hashlib.sha256(via_lf.replace(b"\n", b"\r\n")).hexdigest()
    return hashlib.sha256(via_lf).hexdigest()


def coletar(raiz: Path) -> list[Entrada]:
    entradas: list[Entrada] = []
    for caminho in arquivos_cobertos(raiz):
        digesto, tamanho = hash_de(caminho)
        entradas.append(Entrada(caminho.relative_to(raiz).as_posix(), digesto, tamanho))
    return entradas


def hash_raiz(entradas: list[Entrada]) -> str:
    """Hash agregado do conjunto.

    Concatena `caminho\\0hash\\n` em ordem já determinística. O resultado sintetiza
    o repositório inteiro em 64 caracteres, que é o valor a registrar em ata,
    e-mail de aprovação ou comprovante de entrega.
    """
    digestor = hashlib.sha256()
    for entrada in entradas:
        digestor.update(f"{entrada.caminho}\0{entrada.sha256}\n".encode())
    return digestor.hexdigest()


def escrever(entradas: list[Entrada], raiz: Path) -> None:
    DIR_MANIFESTO.mkdir(parents=True, exist_ok=True)

    # Formato sha256sum: hash, dois espaços, caminho relativo. Duas espaços
    # indicam modo texto, que é o que `sha256sum -c` espera.
    with ARQ_TEXTO.open("w", encoding="utf-8", newline="\n") as fh:
        for entrada in entradas:
            fh.write(f"{entrada.sha256}  {entrada.caminho}\n")

    total_bytes = sum(e.bytes for e in entradas)
    with ARQ_JSON.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(
            {
                "gerado_por": "scripts/gerar_manifesto.py",
                "gerado_em": datetime.now(UTC).replace(microsecond=0).isoformat(),
                "algoritmo": "sha256",
                "cobertura": COBERTURA,
                "total_de_arquivos": len(entradas),
                "total_de_bytes": total_bytes,
                "hash_raiz": hash_raiz(entradas),
                "entradas": [{"caminho": e.caminho, "sha256": e.sha256, "bytes": e.bytes} for e in entradas],
            },
            fh,
            ensure_ascii=False,
            indent=2,
        )
        fh.write("\n")


def verificar(entradas: list[Entrada], raiz: Path) -> int:
    if not ARQ_JSON.exists():
        print("[erro] manifesto ausente. Rode `python scripts/gerar_manifesto.py` primeiro.")
        return 2

    with ARQ_JSON.open(encoding="utf-8") as fh:
        anterior = json.load(fh)

    esperado = {e["caminho"]: e["sha256"] for e in anterior["entradas"]}
    atual = {e.caminho: e.sha256 for e in entradas}

    adicionados = sorted(set(atual) - set(esperado))
    removidos = sorted(set(esperado) - set(atual))
    alterados = sorted(p for p in set(esperado) & set(atual) if esperado[p] != atual[p])

    # Separa as duas causas de divergência. São coisas diferentes: conteúdo
    # alterado exige decisão; fim de linha alterado exige só normalização.
    fim_de_linha = [p for p in alterados if hash_normalizado(raiz / p) == esperado[p]]
    conteudo = [p for p in alterados if p not in set(fim_de_linha)]

    raiz_esperada = anterior.get("hash_raiz")
    raiz_atual = hash_raiz(entradas)

    print("=" * 78)
    print("MANIFESTO — verificação de integridade dos artefatos")
    print("=" * 78)
    print(f"\nhash raiz registrado : {raiz_esperada}")
    print(f"hash raiz recalculado: {raiz_atual}")

    if not (adicionados or removidos or alterados):
        print(f"\n{len(atual)} arquivo(s) conferem byte a byte com o manifesto.")
        print("\nConjunto íntegro: é exatamente o que foi aprovado.")
        return 0

    for rotulo, itens in (
        ("CONTEÚDO ALTERADO", conteudo),
        ("FIM DE LINHA DIVERGENTE", fim_de_linha),
        ("ADICIONADO", adicionados),
        ("REMOVIDO", removidos),
    ):
        if itens:
            print(f"\n{rotulo}: {len(itens)}")
            for caminho in itens:
                print(f"  {caminho}")

    if fim_de_linha:
        print(
            "\nFim de linha divergente não indica alteração editorial: o conteúdo é o\n"
            "mesmo, gravado em CRLF onde o projeto exige LF. Corrija com\n"
            "  python scripts/normalizar_eol.py --aplicar"
        )
        if not conteudo and not adicionados and not removidos:
            return 1

    print("\nSe a alteração foi intencional, regenere o manifesto e versione o novo hash raiz.")
    print("Se não foi, o artefato publicado não é o artefato aprovado: investigue antes de publicar.")
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gera e verifica o manifesto SHA-256 dos artefatos.")
    parser.add_argument("--verificar", action="store_true", help="compara com o manifesto versionado")
    parser.add_argument("--json", action="store_true", help="imprime o manifesto em JSON")
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    args = parser.parse_args(argv)

    entradas = coletar(args.raiz)

    if args.json:
        print(
            json.dumps(
                {
                    "total_de_arquivos": len(entradas),
                    "total_de_bytes": sum(e.bytes for e in entradas),
                    "hash_raiz": hash_raiz(entradas),
                    "entradas": [e.__dict__ for e in entradas],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.verificar:
        return verificar(entradas, args.raiz)

    escrever(entradas, args.raiz)
    total_bytes = sum(e.bytes for e in entradas)
    print(f"manifesto gerado: {len(entradas)} arquivo(s), {total_bytes:,} byte(s)".replace(",", "."))
    print(f"hash raiz: {hash_raiz(entradas)}")
    print(f"  {ARQ_TEXTO.relative_to(args.raiz).as_posix()}")
    print(f"  {ARQ_JSON.relative_to(args.raiz).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
