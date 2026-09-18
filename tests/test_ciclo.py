"""Contrato do ciclo de 21 dias.

O ciclo é a peça mais consequente do projeto: ele decide qual peça vai ao ar
hoje. Um erro de um dia aqui publica o post errado no dia errado — e o erro é
silencioso. Por isso cada fronteira é testada explicitamente, inclusive o
recomeço do ciclo e a data anterior ao início.
"""

from __future__ import annotations

import datetime

import ciclo
import pytest

INICIO = datetime.date(2026, 9, 17)


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        (datetime.date(2026, 9, 16), None),  # véspera: antes do início
        (datetime.date(2026, 9, 17), 1),  # Dia 1
        (datetime.date(2026, 9, 18), 2),  # Dia 2
        (datetime.date(2026, 10, 5), 19),
        (datetime.date(2026, 10, 6), 20),
        (datetime.date(2026, 10, 7), 21),  # último dia do ciclo
        (datetime.date(2026, 10, 8), 1),  # recomeça
        (datetime.date(2026, 10, 28), 21),  # segundo ciclo fecha
        (datetime.date(2026, 10, 29), 1),  # terceiro ciclo abre
        (datetime.date(2027, 9, 17), 9),  # 365 dias depois: 365 % 21 = 8, logo Dia 9
    ],
)
def test_dia_do_ciclo(data: datetime.date, esperado: int | None) -> None:
    assert ciclo.dia_do_ciclo(data) == esperado


def test_antes_do_inicio_nao_inventa_numero() -> None:
    """Antes de 17/09/2026 a resposta é None, nunca 1.

    Publicar "Dia 1" antes de o ciclo existir seria pior do que não publicar:
    daria a impressão de calendário válido a partir de uma data inválida.
    """
    assert ciclo.dia_do_ciclo(datetime.date(2020, 1, 1)) is None
    assert ciclo.dia_do_ciclo(INICIO - datetime.timedelta(days=1)) is None


def test_ancora_do_ciclo() -> None:
    """A âncora e o comprimento do ciclo são contrato, não detalhe interno."""
    assert ciclo.INICIO == INICIO
    assert ciclo.CICLO == 21
    assert len(ciclo.dias()) == 21


def test_round_trip_data_e_dia() -> None:
    """data_do_dia e dia_do_ciclo são inversos dentro do ciclo."""
    for numero in range(1, ciclo.CICLO + 1):
        data = ciclo.data_do_dia(numero)
        assert ciclo.dia_do_ciclo(data) == numero


def test_data_do_dia_fora_da_faixa() -> None:
    for invalido in (0, -1, 22, 100):
        with pytest.raises(ValueError, match="fora da faixa"):
            ciclo.data_do_dia(invalido)


def test_coerencia_com_a_agenda_gerada(dias_do_ciclo: tuple[dict, ...]) -> None:
    """O que o código calcula e o que o markdown mostra têm de ser a mesma coisa."""
    assert len(dias_do_ciclo) == 21
    for indice, dia in enumerate(dias_do_ciclo, 1):
        assert dia["dia"] == indice
        assert dia["data"] == ciclo.data_do_dia(indice).strftime("%d/%m/%Y")


def test_dia_2_e_18_de_setembro() -> None:
    """Trava o valor que já foi entregue: 18/09/2026 é o Dia 2."""
    dados = ciclo.resumo(2)
    assert dados["data"] == "18/09/2026"
    assert dados["semana"] == "sex"
    assert dados["inicio_do_ciclo"] == INICIO


def test_todo_dia_tem_conteudo_completo(dias_do_ciclo: tuple[dict, ...]) -> None:
    """Nenhum dia pode ir ao ar incompleto: sem legenda, sem imagem, sem stories."""
    for dia in dias_do_ciclo:
        assert dia["titulo"].strip(), f"dia {dia['dia']} sem título"
        assert dia["formato"].strip(), f"dia {dia['dia']} sem formato"
        assert dia["horario"].strip(), f"dia {dia['dia']} sem horário"
        assert dia["legenda"].strip(), f"dia {dia['dia']} sem legenda"
        assert dia["stories"].strip(), f"dia {dia['dia']} sem stories"
        assert len(dia["imagens"]) >= 1, f"dia {dia['dia']} sem imagem"


def test_pacote_do_whatsapp_tem_todas_as_secoes() -> None:
    """O pacote é o entregável final: precisa conter os seis blocos exigidos."""
    texto = ciclo.texto_para_whatsapp(2)
    for bloco in (
        "*DIA 2",
        "*Formato:*",
        "*Imagens:*",
        "*Legenda / roteiro:*",
        "*Hashtags:*",
        "*Stories de hoje:*",
    ):
        assert bloco in texto, f"bloco ausente no pacote: {bloco}"


def test_pacote_comeca_pelo_cabecalho() -> None:
    texto = ciclo.texto_para_whatsapp(1)
    primeira_linha = texto.splitlines()[0]
    assert primeira_linha == "*DIA 1 — 17/09/2026 — 19h*"


def test_hashtags_alternam_em_tres_blocos(dias_do_ciclo: tuple[dict, ...]) -> None:
    """Três blocos de hashtags giram pelo ciclo, para não repetir sempre o mesmo."""
    blocos = [d["hashtags"] for d in dias_do_ciclo]
    assert len(set(blocos)) == 3
    assert blocos[0] == blocos[3] == blocos[6]
    assert blocos[0] != blocos[1] != blocos[2]


def test_todo_bloco_de_hashtags_e_profissional(dias_do_ciclo: tuple[dict, ...]) -> None:
    """Hashtag não é enfeite: precisa identificar o perfil e o público.

    E precisa ser segura: nada de "#psicologa" ou "#psicologia", que
    anunciariam uma habilitação que a Diana não tem.
    """
    for dia in dias_do_ciclo:
        for tag in dia["hashtags"].split():
            assert tag.startswith("#")
        assert "#psicanalista" in dia["hashtags"]
        for proibida in ("#psicologa", "#psicologia", "#terapia", "#cura", "#vencer"):
            assert proibida not in dia["hashtags"].lower()


def test_link_do_whatsapp_e_bem_formado() -> None:
    link = ciclo.link_do_whatsapp(2)
    assert link.startswith("https://wa.me/5579998169562?text=")
    assert " " not in link, "espaço cru na URL corta a mensagem no meio"


def test_link_decodifica_de_volta_para_o_pacote() -> None:
    """Invariante central: o que o navegador envia é exatamente o pacote do dia."""
    from urllib.parse import parse_qs, unquote, urlparse

    for numero in (1, 2, 21):
        link = ciclo.link_do_whatsapp(numero)
        consulta = parse_qs(urlparse(link).query)
        assert unquote(consulta["text"][0]) == ciclo.texto_para_whatsapp(numero)


def test_link_escapa_caracteres_que_quebrariam_a_url() -> None:
    """`&` e `#` dentro do texto não podem ser interpretados como parte da URL."""
    from urllib.parse import quote

    link = ciclo.link_do_whatsapp(1)
    corpo = link.split("?text=", 1)[1]
    assert "#" not in corpo
    assert "&" not in corpo
    assert "%23" in quote("#", safe="")  # documenta a escolha de `safe=''`
    assert corpo == quote(ciclo.texto_para_whatsapp(1), safe="")
