#!/usr/bin/env python3
"""Lógica do ciclo de 21 dias — fonte única de verdade em Python.

Por que este módulo existe
--------------------------
O sistema tinha uma assimetria incômoda: o conteúdo dos 21 dias era gerado em
Python, mas a resposta a "que dia é hoje?" existia apenas como JavaScript dentro
de `Agenda-Diaria.html`. Ou seja, a decisão mais consequente do projeto — qual
peça publicar agora — não era testável, não era versionável como código e não
podia ser usada por nenhuma outra ferramenta (linha de comando, CI, relatório).

Este módulo traz essa decisão para o Python sem duplicar conteúdo: ele lê o
calendário e os textos de `gerar_agenda`, que continuam sendo a única fonte.

Convenção do ciclo (contrato público)
-------------------------------------
- O Dia 1 é 17/09/2026 e o ciclo tem 21 dias.
- `dia_do_ciclo(hoje)` devolve 1..21, com recomeço automático a cada 21 dias.
- Antes do início do ciclo devolve `None` — nunca um número inventado, porque
  publicar "Dia 1" no dia errado é pior do que não publicar.
- A data de um dia N do ciclo é `INICIO + (N - 1) dias`.
"""

from __future__ import annotations

import datetime
import sys
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from gerar_agenda import INICIO, WA, build_dias, pacote  # noqa: E402

CICLO = 21

MESES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)


@lru_cache(maxsize=1)
def dias() -> tuple[dict, ...]:
    """Os 21 dias do ciclo, com data, semana, hashtags e textos já resolvidos."""
    return tuple(build_dias())


def dias_desde_o_inicio(hoje: datetime.date) -> int:
    """Diferença em dias entre `hoje` e o Dia 1. Negativo antes do início."""
    return (hoje - INICIO).days


def dia_do_ciclo(hoje: datetime.date) -> int | None:
    """Número do dia do ciclo para uma data, ou None se o ciclo ainda não começou."""
    diferenca = dias_desde_o_inicio(hoje)
    if diferenca < 0:
        return None
    return diferenca % CICLO + 1


def data_do_dia(numero: int) -> datetime.date:
    """Data do enésimo dia do ciclo, validando a faixa."""
    if not 1 <= numero <= CICLO:
        raise ValueError(f"dia do ciclo fora da faixa 1..{CICLO}: {numero}")
    return INICIO + datetime.timedelta(days=numero - 1)


def data_por_extenso(data: datetime.date) -> str:
    return f"{data.day} de {MESES[data.month - 1]} de {data.year}"


def resumo(numero: int) -> dict:
    """Resumo estruturado de um dia — o formato consumido por ferramentas e testes."""
    if numero is None:
        return {
            "dia": None,
            "inicio_do_ciclo": INICIO,
            "mensagem": (f"O ciclo ainda não começou. O Dia 1 está marcado para {data_por_extenso(INICIO)}."),
        }
    dia = dict(dias()[numero - 1])
    dia["data_iso"] = data_do_dia(numero)
    dia["inicio_do_ciclo"] = INICIO
    return dia


def texto_para_whatsapp(numero: int) -> str:
    """O pacote do dia, exatamente como o gerador o escreve na página."""
    return pacote(resumo(numero))


def link_do_whatsapp(numero: int, telefone: str = WA) -> str:
    """Link que abre o WhatsApp com o pacote do dia já escrito.

    `safe=''` é obrigatório: sem ele, `&` e `#` do texto sobreviveriam à
    codificação e cortariam a mensagem no meio, porque o navegador os
    interpretaria como parte da URL e não do parâmetro.
    """
    return f"https://wa.me/{telefone}?text={quote(texto_para_whatsapp(numero), safe='')}"
