#!/usr/bin/env python3
"""Imprime o pacote do dia para copiar e colar, sem abrir o navegador.

Esta é a automação de um passo que era manual. Fazer isso à mão, uma vez por
dia, tem três problemas: consome tempo, depende de contar dias de cabeça e é
onde erros de acentuação aparecem (a codificação do terminal Windows destrói
acentos quando o pipe não é configurado).

O script resolve os três: calcula o dia, imprime o pacote completo e força a
saída em UTF-8.

Uso
---
    python scripts/entregar-do-dia.py
    python scripts/entregar-do-dia.py --data 2026-09-18
    python scripts/entregar-do-dia.py --dia 2 --sem-link
    python scripts/entregar-do-dia.py --json    # para uso por outra ferramenta

Códigos de saída
----------------
    0  pacote entregue
    1  o ciclo ainda não começou
    2  argumento inválido
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ciclo import (
    CICLO,
    data_por_extenso,
    dia_do_ciclo,
    link_do_whatsapp,
    resumo,
    texto_para_whatsapp,
)

SAIDA_OK = 0
SAIDA_ANTES_DO_INICIO = 1
SAIDA_ARGUMENTO = 2


def forcar_utf8() -> None:
    """Garante acentuação correta mesmo quando a saída é redirecionada.

    O console do Windows usa cp1252 por padrão. Sem isto, "—" e "ã" viram
    interrogações e o pacote chega corrompido ao WhatsApp.
    """
    for fluxo in (sys.stdout, sys.stderr):
        reconfigurar = getattr(fluxo, "reconfigure", None)
        if reconfigurar is not None:
            reconfigurar(encoding="utf-8", errors="replace")


def resolver_dia(argumentos: argparse.Namespace) -> int | None:
    if argumentos.dia is not None:
        return argumentos.dia
    if argumentos.data is not None:
        try:
            return dia_do_ciclo(datetime.date.fromisoformat(argumentos.data))
        except ValueError:
            print(f"[erro] data inválida: {argumentos.data}. Use AAAA-MM-DD.", file=sys.stderr)
            raise SystemExit(SAIDA_ARGUMENTO) from None
    return dia_do_ciclo(datetime.date.today())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Entrega o pacote de publicação do dia.")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--data", help="data de referência, no formato AAAA-MM-DD (padrão: hoje)")
    grupo.add_argument("--dia", type=int, help=f"número do dia do ciclo (1..{CICLO})")
    parser.add_argument("--sem-link", action="store_true", help="omite o link pronto")
    parser.add_argument("--json", action="store_true", help="saída estruturada")
    argumentos = parser.parse_args(argv)

    if argumentos.dia is not None and not 1 <= argumentos.dia <= CICLO:
        print(f"[erro] --dia deve estar entre 1 e {CICLO}.", file=sys.stderr)
        return SAIDA_ARGUMENTO

    forcar_utf8()
    numero = resolver_dia(argumentos)
    dados = resumo(numero)

    if numero is None:
        mensagem = dados["mensagem"]
        if argumentos.json:
            print(
                json.dumps(
                    {
                        "dia": None,
                        "inicio_do_ciclo": dados["inicio_do_ciclo"].isoformat(),
                        "mensagem": mensagem,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            print(mensagem)
        return SAIDA_ANTES_DO_INICIO

    pacote = texto_para_whatsapp(numero)
    link = link_do_whatsapp(numero)

    if argumentos.json:
        print(
            json.dumps(
                {
                    "dia": numero,
                    "data": dados["data"],
                    "data_iso": dados["data_iso"].isoformat(),
                    "semana": dados["semana"],
                    "horario": dados["horario"],
                    "formato": dados["formato"],
                    "titulo": dados["titulo"],
                    "imagens": dados["imagens"],
                    "hashtags": dados["hashtags"],
                    "stories": dados["stories"],
                    "texto": pacote,
                    "link": link,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return SAIDA_OK

    linha = "=" * 74
    print(linha)
    print(f"DIA {numero} — {dados['data']} ({dados['semana']}) — {dados['horario']}")
    print(linha)
    print(f"\nTítulo: {dados['titulo']}")
    print(f"Formato: {dados['formato']}")
    print(f"Data por extenso: {data_por_extenso(dados['data_iso'])}")
    print("\nArquivos de imagem, na ordem de publicação (pasta imagens\\):")
    for indice, imagem in enumerate(dados["imagens"], 1):
        print(f"  {indice}. imagens\\{imagem}")
    print("\n" + linha)
    print("PACOTE PARA O WHATSAPP (copie daqui para baixo)")
    print(linha + "\n")
    print(pacote)
    if not argumentos.sem_link:
        print("\n" + linha)
        print("LINK PRONTO (abre o WhatsApp com o texto já escrito)")
        print(linha + "\n")
        print(link)
        print(
            "\nClicar abre o WhatsApp com o texto escrito. Envie para"
            "\n«Mensagem para você mesma» para guardar o plano do dia, ou para uma cliente."
        )
    return SAIDA_OK


if __name__ == "__main__":
    sys.exit(main())
