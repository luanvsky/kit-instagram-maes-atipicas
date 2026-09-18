#!/usr/bin/env python3
"""Normaliza o fim de linha dos arquivos de texto para LF.

Por que isso é um requisito, e não uma preferência de estilo
-----------------------------------------------------------
O terceiro portão de qualidade atesta que cada artefato publicado é *o mesmo*
artefato aprovado, comparando o hash SHA-256 do conteúdo em disco. Um hash
calculado sobre bytes só é comparável entre máquinas se os bytes forem os mesmos.
Um arquivo de texto gravado com CRLF no Windows e com LF no Linux produz dois
hashes diferentes para o mesmo conteúdo.

Havia, portanto, duas saídas:

    1. relaxar a atestação, calculando o hash sobre o conteúdo normalizado; ou
    2. exigir uma forma canônica de fim de linha em disco.

A primeira foi descartada porque destrói a única propriedade que torna o
manifesto útil: ele é verificável por `sha256sum -c`, uma ferramenta de terceiro
que não conhece as nossas regras de normalização. Uma atestação que só o próprio
produtor consegue verificar não é uma atestação.

A segunda é a adotada aqui. `.gitattributes` já declara LF como forma canônica
para todo texto, exceto os scripts que o Windows exige em CRLF. Este script é o
que garante que a cópia de trabalho obedeça à declaração — inclusive para
arquivos criados fora do Git, que é como o problema aparece na prática.

Uso
---
    python scripts/normalizar_eol.py              # verifica (padrão)
    python scripts/normalizar_eol.py --aplicar    # corrige
    python scripts/normalizar_eol.py --json       # saída legível por máquina

Códigos de saída
----------------
    0  todos os arquivos de texto estão em LF
    1  há arquivo em CRLF (`--aplicar` corrige)
    2  erro de configuração
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gerar_manifesto import (
    EXTENSOES_BINARIAS,
    EXTENSOES_CRLF,
    RAIZ,
    arquivos_cobertos,
)

SAIDA_OK = 0
SAIDA_DIVERGENCIA = 1
SAIDA_CONFIG = 2


def exige_lf(caminho: Path) -> bool:
    """Um arquivo entra na normalização se for texto e se LF for sua forma canônica."""
    sufixo = caminho.suffix.lower()
    if sufixo in EXTENSOES_BINARIAS or sufixo in EXTENSOES_CRLF:
        return False
    try:
        with caminho.open("rb") as fh:
            inicio = fh.read(8192)
    except OSError:
        return False
    # Um NUL nos primeiros KB indica binário que escapou da lista de extensões.
    # Reescrever um arquivo desses seria corrupção, não normalização.
    return b"\x00" not in inicio


def arquivos_com_crlf(raiz: Path) -> list[Path]:
    """Arquivos de texto, dentro da cobertura do manifesto, gravados em CRLF."""
    encontrados: list[Path] = []
    for caminho in arquivos_cobertos(raiz):
        if not exige_lf(caminho):
            continue
        try:
            bruto = caminho.read_bytes()
        except OSError:
            continue
        if b"\r\n" in bruto:
            encontrados.append(caminho)
    return encontrados


def verificar(raiz: Path, usar_json: bool) -> int:
    divergentes = arquivos_com_crlf(raiz)

    if usar_json:
        print(
            json.dumps(
                {
                    "verificado_em": raiz.as_posix(),
                    "arquivos_em_crlf": [p.relative_to(raiz).as_posix() for p in divergentes],
                    "total": len(divergentes),
                    "conforme": not divergentes,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return SAIDA_OK if not divergentes else SAIDA_DIVERGENCIA

    print("=" * 78)
    print("FIM DE LINHA — conformidade com a forma canônica (LF)")
    print("=" * 78)

    if not divergentes:
        print("\nTodos os arquivos de texto estão em LF. Manifesto comparável entre sistemas.")
        return SAIDA_OK

    print(f"\n{len(divergentes)} arquivo(s) em CRLF, onde o projeto exige LF:\n")
    for caminho in divergentes:
        print(f"  {caminho.relative_to(raiz).as_posix()}")
    print(
        "\nO conteúdo não está errado; a forma de gravação está. Corrija com\n"
        "  python scripts/normalizar_eol.py --aplicar\n"
        "e regenere o manifesto se ele já tiver sido gerado."
    )
    return SAIDA_DIVERGENCIA


def aplicar(raiz: Path) -> int:
    divergentes = arquivos_com_crlf(raiz)
    if not divergentes:
        print("Nada a fazer: todos os arquivos de texto já estão em LF.")
        return SAIDA_OK

    convertidos = 0
    for caminho in divergentes:
        bruto = caminho.read_bytes()
        # Só CRLF é convertido. Um CR isolado (clássico do Mac OS antigo) é sinal
        # de arquivo corrompido ou binário mal classificado, e reescrevê-lo
        # silenciosamente esconderia o problema em vez de resolvê-lo.
        caminho.write_bytes(bruto.replace(b"\r\n", b"\n"))
        convertidos += 1
        print(f"  convertido  {caminho.relative_to(raiz).as_posix()}")

    print(f"\n{convertidos} arquivo(s) normalizado(s) para LF.")
    return SAIDA_OK


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Normaliza o fim de linha dos arquivos de texto para LF.")
    parser.add_argument("--aplicar", action="store_true", help="corrige em vez de apenas verificar")
    parser.add_argument("--json", action="store_true", help="imprime o resultado em JSON")
    parser.add_argument("--raiz", type=Path, default=RAIZ)
    args = parser.parse_args(argv)

    if not args.raiz.is_dir():
        print(f"[erro] raiz inexistente: {args.raiz}")
        return SAIDA_CONFIG

    if args.aplicar:
        return aplicar(args.raiz)
    return verificar(args.raiz, args.json)


if __name__ == "__main__":
    sys.exit(main())
