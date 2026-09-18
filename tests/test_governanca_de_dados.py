"""Governança de dados pessoais.

O projeto publica nome e telefone da titular por decisão profissional: é
material de divulgação de um serviço. Isso não é um problema a eliminar, é um
conjunto de dados a manter sob controle. O que estes testes protegem é a
fronteira:

- o que é esperado continua sendo o esperado (sem crescimento silencioso);
- o que nunca pode existir (CPF, cartão, credencial, e-mail, nome de terceiro)
  não existe;
- o que é local e sensível não entra no controle de versão.

Este é o ponto de contato mais direto entre o repositório e a linha de pesquisa
em governança de dados: dado pessoal inventariado, com base legal declarada,
finalidade e valor de referência verificável.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

CATEGORIAS_VALIDAS = {"critico", "inventariado"}
DADOS_ESPERADOS = {"nome_da_titular", "telefone_da_titular", "link_whatsapp", "perfil_social"}

SEGREDOS_PROIBIDOS = [".env", ".env.local", "id_rsa", "credentials.json", "secrets.yml"]


def _linha_telefonica(valor: str) -> str:
    """Reduz uma grafia de telefone a DDD + últimos 8 dígitos.

    Comparar os dígitos crus não serve: o mesmo celular aparece com e sem o
    nono dígito, e a diferença no meio da cadeia esconde que é a mesma linha.
    A parte estável de um número brasileiro é o DDD somado aos oito dígitos
    finais.
    """
    digitos = re.sub(r"\D", "", valor)
    if digitos.startswith("55") and len(digitos) > 11:
        digitos = digitos[2:]
    return digitos[:2] + digitos[-8:]


# A mesma linha, escrita de duas formas no material. Ver o teste de telefone.
FORMAS_DE_TELEFONE_CONHECIDAS = {"(79) 9 9816-9562", "79 9816-9562"}

# O que nunca pode estar no manifesto: o diretório criado pela CLI da Vercel,
# que guarda projectId e orgId. O arquivo irmão `site/.vercelignore` é
# configuração legítima e deve permanecer versionado.
CAMINHO_LOCAL_DA_VERCEL = ".vercel"


# ---------------------------------------------------------------------------
# A política declarada é coerente
# ---------------------------------------------------------------------------
def test_toda_categoria_e_valida(config_pii: dict) -> None:
    for padrao in config_pii["padroes"]:
        assert padrao["categoria"] in CATEGORIAS_VALIDAS, (
            f"padrão {padrao['id']} com categoria desconhecida: {padrao['categoria']}"
        )


def test_todo_padrao_tem_motivo_declarado(config_pii: dict) -> None:
    """Sem motivo escrito, quem chega depois não sabe se pode remover a regra."""
    for padrao in config_pii["padroes"]:
        assert padrao.get("motivo", "").strip(), f"padrão {padrao['id']} sem motivo declarado"
        assert len(padrao["motivo"]) > 40, f"padrão {padrao['id']} com motivo superficial"


def test_todo_ruido_e_justificado(config_pii: dict) -> None:
    """Ruído não justificado vira falso positivo tolerado em silêncio."""
    for ruido in config_pii.get("ruido", []):
        assert ruido.get("motivo", "").strip(), f"ruído {ruido['id']} sem motivo"


def test_politica_declara_base_legal_e_responsavel(config_pii: dict) -> None:
    """Dado pessoal sem base legal declarada é tratamento irregular."""
    meta = config_pii["meta"]
    assert "LGPD" in meta["base_legal"]
    assert meta["titular_responsavel"] == "Diana Santos de Melo"
    assert meta["documentacao"] == "docs/governanca-de-dados.md"
    assert meta["versao"]


def test_documento_de_governanca_existe(raiz: Path, config_pii: dict) -> None:
    """A política aponta para uma documentação; ela precisa existir de fato."""
    caminho = raiz / config_pii["meta"]["documentacao"]
    assert caminho.exists(), f"documentação declarada ausente: {caminho.name}"


def test_identificador_de_terceiro_e_critico(config_pii: dict) -> None:
    """Nome de terceiro é a única categoria crítica que o corpus poderia produzir."""
    por_id = {p["id"]: p for p in config_pii["padroes"]}
    assert por_id["nome_de_terceiro"]["categoria"] == "critico"
    assert por_id["cpf"]["categoria"] == "critico"
    assert por_id["email"]["categoria"] == "critico"
    assert por_id["credencial"]["categoria"] == "critico"
    assert por_id["cartao_de_credito"]["categoria"] == "critico"


# ---------------------------------------------------------------------------
# O inventário corresponde à realidade
# ---------------------------------------------------------------------------
def test_inventario_estavel(raiz: Path) -> None:
    """Nenhum dado pessoal novo apareceu desde a última aprovação.

    O portão imprime texto acentuado. Sem ``PYTHONIOENCODING``, um ``stdout``
    redirecionado no Windows usa a página de código local e o próprio relatório
    de conformidade chega truncado — que é o pior lugar possível para um erro de
    codificação.
    """
    ambiente = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    resultado = subprocess.run(
        [sys.executable, str(raiz / "scripts" / "verificar_pii.py")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=ambiente,
        cwd=raiz,
        check=False,
    )
    assert resultado.returncode == 0, (
        "apareceu dado pessoal não inventariado:\n" + resultado.stdout + resultado.stderr
    )


def test_inventario_contem_apenas_o_esperado(inventario_pii: dict) -> None:
    """O conjunto de categorias é fechado: qualquer nova categoria é revisão.

    Este teste é intencionalmente rígido. Ele falha quando um padrão novo passa
    a encontrar ocorrências — o que significa que dado pessoal de um tipo novo
    entrou no material e precisa ser decidido conscientemente, não absorvido.
    """
    encontrados = set(inventario_pii["valores"])
    inesperados = encontrados - DADOS_ESPERADOS
    assert not inesperados, (
        f"categorias de dado pessoal não previstas: {sorted(inesperados)}. "
        "Se for intencional, atualize DADOS_ESPERADOS e o documento de governança."
    )


def test_inventario_nao_tem_dado_critico(inventario_pii: dict) -> None:
    for categoria in ("cpf", "cartao_de_credito", "credencial", "email", "nome_de_terceiro"):
        assert categoria not in inventario_pii["valores"], f"dado crítico inventariado: {categoria}"


def test_telefone_inventariado_e_o_oficial(inventario_pii: dict) -> None:
    """O telefone divulgado é um só: outro número seria dado pessoal novo.

    As duas formas conhecidas são a mesma linha:

    - ``(79) 9 9816-9562`` — forma nacional, com o nono dígito do celular;
    - ``79 9816-9562`` — forma que aparece no metadado schema.org de
      `site/index.html`, sem o nono dígito.

    A divergência de notação é dívida registrada em `docs/roadmap.md`. O que
    este teste garante é que não surja um *número* novo — não apenas uma grafia
    nova — no material publicado.
    """
    valores = set(inventario_pii["valores"]["telefone_da_titular"])
    assert valores == FORMAS_DE_TELEFONE_CONHECIDAS, (
        f"formas de telefone inesperadas: {sorted(valores)}. "
        "Um número novo no material é dado pessoal novo: revise antes de aceitar."
    )
    normalizados = {_linha_telefonica(valor) for valor in valores}
    assert normalizados == {"7998169562"}, (
        f"o material divulga mais de um número de telefone: {sorted(valores)}"
    )


def test_handle_inventariado_e_o_oficial(inventario_pii: dict) -> None:
    assert set(inventario_pii["valores"]["perfil_social"]) == {"@_dianasilvas"}


def test_linha_de_base_tem_observacao_de_uso(inventario_pii: dict) -> None:
    """O arquivo precisa se explicar para quem o abrir sem contexto."""
    assert inventario_pii["observacao"].strip()
    assert inventario_pii["gerado_por"] == "scripts/verificar_pii.py"
    assert inventario_pii["versao_da_politica"]


# ---------------------------------------------------------------------------
# Higiene de segredos e de estado local
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("nome", SEGREDOS_PROIBIDOS)
def test_nenhum_arquivo_de_segredo_versionado(raiz: Path, nome: str) -> None:
    achados = [p.relative_to(raiz).as_posix() for p in raiz.rglob(nome) if ".git" not in p.parts]
    assert not achados, f"arquivo de segredo presente no repositório: {achados}"


def test_nenhuma_chave_privada_no_repositorio(raiz: Path) -> None:
    for extensao in ("*.pem", "*.key", "*.p12", "*.pfx"):
        achados = [p.relative_to(raiz).as_posix() for p in raiz.rglob(extensao) if ".git" not in p.parts]
        assert not achados, f"chave privada versionada: {achados}"


def test_vercelignore_permanece_versionado(raiz: Path) -> None:
    """Contraponto do teste anterior: nem tudo que fala em `.vercel` é sensível."""
    assert (raiz / "site" / ".vercelignore").is_file()


def test_gitignore_cobre_o_estado_local_da_vercel(raiz: Path) -> None:
    """`site/.vercel/project.json` contém projectId e orgId da conta de deploy."""
    gitignore = (raiz / ".gitignore").read_text(encoding="utf-8")
    assert ".vercel" in gitignore
    for fragmento in (".env", "*.pem", "*.key", "__pycache__"):
        assert fragmento in gitignore, f".gitignore não cobre {fragmento}"


def test_estado_local_da_vercel_nao_esta_no_indice_git(raiz: Path) -> None:
    """Confirma no próprio Git que o arquivo sensível está fora do índice."""
    if not (raiz / ".git").exists():
        pytest.skip("repositório ainda não inicializado")
    resultado = subprocess.run(
        ["git", "check-ignore", "-q", "site/.vercel/project.json"],
        cwd=raiz,
        check=False,
    )
    assert resultado.returncode == 0, "site/.vercel/project.json não está sendo ignorado pelo Git"


def test_estado_local_da_vercel_nao_esta_rastreado(raiz: Path) -> None:
    if not (raiz / ".git").exists():
        pytest.skip("repositório ainda não inicializado")
    resultado = subprocess.run(
        ["git", "ls-files", "site/.vercel"],
        cwd=raiz,
        capture_output=True,
        text=True,
        check=False,
    )
    assert not resultado.stdout.strip(), f"arquivos sensíveis rastreados: {resultado.stdout}"


def test_projeto_json_da_vercel_nao_vai_para_o_manifesto(raiz: Path) -> None:
    """O manifesto é versionado: não pode conter identificadores da conta.

    A checagem é por *componente* de caminho: `.vercelignore` é um arquivo
    legítimo de configuração e não pode ser confundido com o diretório
    `.vercel/`.
    """
    manifesto = json.loads((raiz / "manifest" / "artefatos.json").read_text(encoding="utf-8"))
    vazamentos = [
        e["caminho"] for e in manifesto["entradas"] if CAMINHO_LOCAL_DA_VERCEL in Path(e["caminho"]).parts
    ]
    assert not vazamentos, f"identificadores da conta de deploy no manifesto: {vazamentos}"
