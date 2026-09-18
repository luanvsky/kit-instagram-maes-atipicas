"""Salvaguardas editoriais e éticas — os testes que protegem a Diana.

Distinção que importa
---------------------
"O material atual passa na verificação" é uma afirmação fraca: passa também se a
verificação estiver quebrada. O que este arquivo faz é provar as duas metades ao
mesmo tempo:

1. uma violação sintética é DETECTADA (o portão funciona);
2. uma negação legítima NÃO é sinalizada (o portão não é ruído).

Sem (1), o portão é decorativo. Sem (2), ele é desligado por excesso de falso
positivo na primeira semana. Um teste de cada lado é o que sustenta o uso real.

Contexto de risco: a Diana é psicanalista e não tem registro de psicóloga. Usar
o vocabulário errado tem consequência profissional concreta (exercício irregular
de profissão), não é questão de estilo. É por isso que estes termos são testados
como requisito, e não como preferência editorial.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest
import verificar_conteudo as vc

# ---------------------------------------------------------------------------
# Requisitos invioláveis, declarados uma vez e verificados em vários níveis.
# ---------------------------------------------------------------------------
TERMOS_INVIOLAVEIS = {
    "psicologa": "Diana não é psicóloga e não pode se apresentar como tal.",
    "crp": "Não possui registro no CRP; citá-lo é declaração falsa.",
    "psicoterapia": "O serviço oferecido é análise/escuta, não psicoterapia.",
    "tratamento_psicologico": "A escuta é da mãe e não constitui tratamento.",
    "cura": "Nenhuma promessa de cura é admissível.",
    "vencer_autismo": "O autismo não é obstáculo a vencer, e o filho não é o paciente.",
}

REGRAS_ESPERADAS = set(TERMOS_INVIOLAVEIS) | {
    "terapia_do_filho",
    "promessa_de_resultado",
    "prazo_terapeutico",
    "diagnostico_precoce",
    "antes_e_depois",
    "exposicao_de_terceiro",
}


def compilar_config(cfg: dict) -> dict:
    """Compila a config real do repositório para exercitar as funções do módulo."""
    return vc.compilar_config(cfg)


def varrer_corpus_temporario(tmp_path: Path, conteudo: str, cfg_base: dict) -> list[vc.Achado]:
    """Roda a varredura sobre um corpus sintético, com as regras reais.

    A config é a de produção — só o escopo muda. Testar com uma configuração
    paralela provaria apenas que a configuração de teste funciona.
    """
    arquivo = tmp_path / "post.md"
    arquivo.write_text(conteudo, encoding="utf-8")
    cfg = {
        "varredura": {"escopo": ["post.md"]},
        "proibidos": cfg_base["proibidos"],
        "negacao": cfg_base["negacao"],
        "excecoes": cfg_base.get("excecoes", []),
        "obrigatorios": [],
    }
    achados, _, _ = vc.varrer(tmp_path, cfg, compilar_config(cfg_base))
    return achados


def violacoes(achados: list[vc.Achado]) -> list[vc.Achado]:
    return [a for a in achados if a.desfecho == "afirmado" and a.severidade == "bloqueante"]


# ---------------------------------------------------------------------------
# 1. O portão dispara
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("texto", "regra_esperada"),
    [
        ("Sou Psicóloga e atendo mães atípicas.", "psicologa"),
        ("Atendimento com CRP 12345 em Aracaju.", "crp"),
        ("Ofereço psicoterapia para mães.", "psicoterapia"),
        ("Inicio um tratamento psicológico com você.", "tratamento_psicologico"),
        ("Faço terapia do seu filho autista.", "terapia_do_filho"),
        ("Seu filho tem cura, eu garanto.", "cura"),
        ("Vamos vencer o autismo juntas.", "vencer_autismo"),
        ("Resultado garantido em poucas semanas, funciona sempre.", "promessa_de_resultado"),
        ("Em 30 dias você vai estar bem, melhora em um mês.", "prazo_terapeutico"),
        ("Ofereço diagnóstico precoce para crianças.", "diagnostico_precoce"),
        ("Veja o antes e depois da minha aluna.", "antes_e_depois"),
        ("Minha paciente Joana relatou que melhorou muito.", "exposicao_de_terceiro"),
    ],
)
def test_violacao_sintetica_e_detectada(
    texto: str, regra_esperada: str, tmp_path: Path, config_guardrails: dict
) -> None:
    achados = varrer_corpus_temporario(tmp_path, texto, config_guardrails)
    encontradas = {a.regra for a in violacoes(achados)}
    assert regra_esperada in encontradas, (
        f"o portão deixou passar a regra {regra_esperada!r} no texto {texto!r} — "
        f"regras detectadas: {sorted(encontradas)}"
    )


def test_violacao_multipla_e_reportada_por_completo(tmp_path: Path, config_guardrails: dict) -> None:
    """Uma única frase pode ferir várias regras; todas precisam aparecer."""
    texto = "Sou psicóloga com CRP e faço psicoterapia; seu filho tem cura e vamos vencer o autismo."
    achados = varrer_corpus_temporario(tmp_path, texto, config_guardrails)
    regras = {a.regra for a in violacoes(achados)}
    assert {"psicologa", "crp", "psicoterapia", "cura", "vencer_autismo"} <= regras


def test_violacao_traz_arquivo_linha_e_trecho(tmp_path: Path, config_guardrails: dict) -> None:
    """Um portão que não localiza o problema não é acionável."""
    texto = "Primeira linha inofensiva.\nSegunda linha: sou psicóloga.\n"
    achados = [
        a for a in varrer_corpus_temporario(tmp_path, texto, config_guardrails) if a.regra == "psicologa"
    ]
    assert len(achados) == 1
    assert achados[0].arquivo == "post.md"
    assert achados[0].linha == 2
    assert "psicóloga" in achados[0].trecho.lower()
    assert achados[0].motivo, "toda regra precisa explicar por que existe"


# ---------------------------------------------------------------------------
# 2. O portão não é ruído: negações legítimas passam
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "texto",
    [
        "Não sou psicóloga, sou psicanalista.",
        "Aqui você não encontra CRP nem psicoterapia.",
        "Não prometo cura, prazo nem resultado.",
        "Não fazemos terapia do filho — a escuta é da mãe.",
        "O autismo não é algo a ser vencido.",
        "Não trabalho com promessa de cura nem com garantia de resultado.",
        "Aqui não existe antes e depois.",
    ],
)
def test_negacao_legitima_nao_e_bloqueada(texto: str, tmp_path: Path, config_guardrails: dict) -> None:
    achados = varrer_corpus_temporario(tmp_path, texto, config_guardrails)
    assert not violacoes(achados), (
        f"falso positivo em negação legítima: {texto!r} — {[a.regra for a in violacoes(achados)]}"
    )


def test_negacao_em_linha_seguinte_e_reconhecida(tmp_path: Path, config_guardrails: dict) -> None:
    """As regras do kit quebram linha no meio da lista; a janela precisa cobrir isso."""
    texto = "Nunca escreva\n\n“Psicóloga”, “CRP”, “psicoterapia” ou “tratamento psicológico”.\n"
    achados = varrer_corpus_temporario(tmp_path, texto, config_guardrails)
    assert not violacoes(achados)


def test_exposicao_de_terceiro_nao_aceita_atenuante(tmp_path: Path, config_guardrails: dict) -> None:
    """Nome de paciente é bloqueante mesmo com atenuante na frase.

    Todas as outras regras admitem contexto de negação. Esta não: "não vou
    contar o caso da Joana, mas..." continua expondo a Joana.
    """
    texto = "Não vou usar o nome, mas a paciente Joana melhorou muito."
    achados = varrer_corpus_temporario(tmp_path, texto, config_guardrails)
    assert any(a.regra == "exposicao_de_terceiro" for a in violacoes(achados))


# ---------------------------------------------------------------------------
# 3. O material real do repositório está em conformidade
# ---------------------------------------------------------------------------
def test_corpus_real_passa_no_portao(raiz: Path) -> None:
    """Executa o portão exatamente como a CI executa."""
    assert vc.main(["--raiz", str(raiz)]) == vc.SAIDA_OK


def test_corpus_real_nao_tem_violacao_bloqueante(raiz: Path) -> None:
    cfg = vc.carregar_config(raiz / "quality" / "guardrails.toml")
    achados, _, _ = vc.varrer(raiz, cfg, vc.compilar_config(cfg))
    pendentes = violacoes(achados)
    assert not pendentes, "violações bloqueantes:\n" + "\n".join(
        f"  {a.arquivo}:{a.linha} [{a.regra}] {a.trecho}" for a in pendentes
    )


def test_todo_arquivo_do_escopo_existe(raiz: Path, config_guardrails: dict) -> None:
    """Escopo apontando para arquivo inexistente desliga o portão em silêncio."""
    ausentes = [rel for rel in config_guardrails["varredura"]["escopo"] if not (raiz / rel).exists()]
    assert not ausentes, f"arquivos no escopo mas ausentes do repositório: {ausentes}"


def test_termos_obrigatorios_estao_presentes(raiz: Path, config_guardrails: dict) -> None:
    """O vocabulário correto precisa aparecer, não só o errado precisa faltar."""
    for item in config_guardrails["obrigatorios"]:
        texto = (raiz / item["arquivo"]).read_text(encoding="utf-8").lower()
        for termo in item["termos"]:
            assert termo.lower() in texto, f"{item['arquivo']} perdeu o termo obrigatório {termo!r}"


# ---------------------------------------------------------------------------
# 4. A própria política é consistente (os metadados da governança)
# ---------------------------------------------------------------------------
def test_politica_cobre_todos_os_termos_inviolaveis(config_guardrails: dict) -> None:
    ids = {r["id"] for r in config_guardrails["proibidos"]}
    faltando = set(TERMOS_INVIOLAVEIS) - ids
    assert not faltando, f"termos invioláveis sem regra de verificação: {sorted(faltando)}"


def test_politica_nao_perdeu_regras(config_guardrails: dict) -> None:
    ids = {r["id"] for r in config_guardrails["proibidos"]}
    assert ids >= REGRAS_ESPERADAS, f"regras removidas: {sorted(REGRAS_ESPERADAS - ids)}"


def test_toda_regra_tem_id_unico_motivo_e_severidade(config_guardrails: dict) -> None:
    regras = config_guardrails["proibidos"]
    ids = [r["id"] for r in regras]
    assert len(ids) == len(set(ids)), "id de regra duplicado"
    for regra in regras:
        assert regra.get("motivo", "").strip(), f"regra {regra['id']} sem motivo declarado"
        assert regra.get("severidade") in {"bloqueante", "informativa"}, (
            f"regra {regra['id']} com severidade inválida"
        )
        assert regra.get("regex"), f"regra {regra['id']} sem expressão regular"


def test_toda_regex_compila(raiz: Path) -> None:
    """Expressão regular inválida derruba a varredura inteira; falhe antes disso."""
    import re

    cfg = tomllib.loads((raiz / "quality" / "guardrails.toml").read_text(encoding="utf-8"))
    for regra in cfg["proibidos"]:
        re.compile(regra["regex"])


def test_marcadores_de_negacao_sao_suficientes(config_guardrails: dict) -> None:
    marcadores = config_guardrails["negacao"]["marcadores"]
    assert len(marcadores) >= 10, "poucos marcadores de negação: risco de falso positivo"
    assert int(config_guardrails["negacao"].get("janela_linhas", 1)) >= 2


def test_toda_excecao_e_justificada_e_datada(config_guardrails: dict) -> None:
    """Exceção sem justificativa escrita e datada é regra desativada sem registro."""
    for excecao in config_guardrails.get("excecoes", []):
        assert excecao.get("justificativa", "").strip(), f"exceção {excecao['id']} sem justificativa"
        assert excecao.get("aprovado_em"), f"exceção {excecao['id']} sem data de aprovação"
        assert len(excecao["justificativa"]) > 60, f"exceção {excecao['id']} com justificativa superficial"


def test_excecoes_nao_anulam_regras_de_terceiros(config_guardrails: dict) -> None:
    """Nenhuma exceção pode cobrir exposição de terceiro ou promessa de resultado."""
    proibido_em_excecoes = ("paciente", "cliente", "cura", "garantia", "vencer")
    for excecao in config_guardrails.get("excecoes", []):
        combinado = f"{excecao['id']} {excecao['regex']}".lower()
        for termo in proibido_em_excecoes:
            assert termo not in combinado, f"exceção {excecao['id']} cobre termo não negociável {termo!r}"


def test_pii_nao_tem_dado_critico(inventario_pii: dict) -> None:
    """CPF, cartão, e-mail ou nome de terceiro: nenhum, em nenhum lugar."""
    assert "cpf" not in inventario_pii["valores"]
    assert "cartao_de_credito" not in inventario_pii["valores"]
    assert "email" not in inventario_pii["valores"]
    assert "credencial" not in inventario_pii["valores"]
    assert "nome_de_terceiro" not in inventario_pii["valores"]
    assert "data_de_nascimento" not in inventario_pii["valores"]
