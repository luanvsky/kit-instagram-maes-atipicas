"""Testes dos metadados do repositório.

Metadado é o tipo de coisa que não quebra nada quando está errado: o mesmo
commit passa, a CI fica verde, o material continua publicando. O erro só aparece
meses depois, quando alguém tenta citar o trabalho e a citação não resolve, ou
quando um indexador lê um `CITATION.cff` malformado e o registro simplesmente não
existe em lugar nenhum.

Há ainda um motivo específico para testar o `CITATION.cff`: ele foi escrito à mão
e a primeira versão tinha um defeito silencioso — comentários YAML dentro de
itens de lista produzem entradas `null`, e o arquivo continua *parseável*. Um
YAML válido com itens vazios é indistinguível, para quem só abre o arquivo, de um
YAML correto. O teste abaixo existe porque o erro já aconteceu uma vez.
"""

from __future__ import annotations

import fnmatch
import json
import re
import tomllib
from pathlib import Path

import pytest
import yaml

# -----------------------------------------------------------------------------
# Vocabulário do repositório, em um lugar só
# -----------------------------------------------------------------------------

ARQUIVOS_COM_MARCADOR_DESCONHECIDO = {
    # Arquivos que contêm marcador no estado de molde, isto é, em um clone antes
    # da publicação. A lista é fechada de propósito: qualquer arquivo novo com
    # marcador faz este teste reprovar, o que força uma decisão explícita sobre
    # ele em vez de deixar um link quebrado em algum canto do repositório.
    "CHANGELOG.md",
    "CITATION.cff",
    "LICENSE-CODE",
    ".github/CODEOWNERS",
    ".github/dependabot.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
}

ARQUIVOS_QUE_DECLARAM_O_MARCADOR = {
    # Aqui os marcadores são o *assunto*, não um resquício esquecido: o script de
    # publicação precisa conhecer a string para substituí-la, e este arquivo
    # precisa conhecê-la para conferir que a substituição cobriu todas. Excluí-los
    # da varredura é obrigatório; esquecê-los faria o teste reprovar sozinho.
    "scripts/publicar-no-github.ps1",
    "tests/test_metadados.py",
}

# Os marcadores, isto é, o que precisa *deixar* de existir no repositório
# publicado. O que a substituição coloca no lugar deles (o handle e o nome do
# titular) não é marcador, e por isso não entra nesta lista: classificar o
# resultado como marcador foi o erro que deixou a primeira publicação passar com
# a tabela do próprio script já substituída. Ver a seção "Marcadores de
# publicação" no fim deste arquivo.
MARCADORES = ("SEU-USUARIO", "TITULAR-DO-REPOSITORIO", "<TITULAR DO REPOSITÓRIO>")

# Os portões e onde eles precisam estar declarados. Se um deles existe no
# repositório mas não é executado pela automação, ele é documentação, não
# controle — e a diferença entre os dois é a diferença entre este projeto e um
# repositório de arquivos.
PORTOES = {
    "scripts/normalizar_eol.py": "forma canônica de fim de linha",
    "scripts/verificar_conteudo.py": "salvaguardas editoriais e éticas",
    "scripts/verificar_pii.py": "inventário de dados pessoais",
    "scripts/gerar_manifesto.py": "integridade dos artefatos",
}

TERMOS_DA_LINHA_DE_PESQUISA = (
    "governança de dados",
    "transparência",
    "contabilidade pública",
)


def _ler(raiz: Path, relativo: str) -> str:
    return (raiz / relativo).read_text(encoding="utf-8")


def _cff(raiz: Path) -> dict:
    return yaml.safe_load(_ler(raiz, "CITATION.cff"))


def _todos_os_textos(raiz: Path) -> dict[str, str]:
    """Todos os arquivos de texto do repositório, fora o que é gerado ou binário."""
    ignorar = {".git", "manifest", "__pycache__", ".pytest_cache", ".ruff_cache", ".vercel"}
    binarias = {".png", ".jpg", ".jpeg", ".ico", ".woff", ".woff2", ".ttf", ".pyc"}
    encontrados: dict[str, str] = {}
    for caminho in raiz.rglob("*"):
        if not caminho.is_file():
            continue
        relativo = caminho.relative_to(raiz)
        if any(parte in ignorar for parte in relativo.parts):
            continue
        if caminho.suffix.lower() in binarias:
            continue
        try:
            encontrados[relativo.as_posix()] = caminho.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
    return encontrados


# -----------------------------------------------------------------------------
# Versionamento
# -----------------------------------------------------------------------------


def test_versao_do_pacote_e_da_citacao_coincidem(raiz: Path) -> None:
    """A versão do pacote, a da citação e a do changelog contam a mesma história.

    Três arquivos declaram a mesma versão por motivos diferentes: o
    `pyproject.toml` porque empacota, o `CITATION.cff` porque identifica, e o
    `CHANGELOG.md` porque registra. Nada obriga os três a concordarem, e é
    exatamente por isso que eles divergem em silêncio.
    """
    with (raiz / "pyproject.toml").open("rb") as fh:
        versao_pacote = tomllib.load(fh)["project"]["version"]

    cff = _cff(raiz)
    assert cff["version"] == versao_pacote, (
        f"CITATION.cff declara {cff['version']!r} e pyproject.toml declara {versao_pacote!r}"
    )

    citacao_preferida = cff.get("preferred-citation", {})
    assert citacao_preferida.get("version") == versao_pacote, (
        "a versão em preferred-citation divergiu: quem citar o trabalho recebe uma "
        "referência que aponta para outra versão"
    )

    changelog = _ler(raiz, "CHANGELOG.md")
    assert re.search(rf"^## \[{re.escape(versao_pacote)}\] — \d{{4}}-\d{{2}}-\d{{2}}$", changelog, re.M), (
        f"não há seção '## [{versao_pacote}] — AAAA-MM-DD' no CHANGELOG.md"
    )
    assert "## [Não publicado]" in changelog, (
        "o CHANGELOG.md perdeu a seção [Não publicado]: sem ela, a próxima mudança "
        "não tem onde ser registrada antes da release"
    )


def test_politicas_declararam_a_propria_versao(raiz: Path) -> None:
    """`quality/*.toml` são versionados por conta própria, não pela release.

    Uma salvaguarda pode mudar (1.2.0) enquanto o material publicado continua na
    mesma versão (1.0.0). Amarrar as duas faria cada ajuste de regra parecer uma
    nova versão do conteúdo entregue à Diana — e o número deixaria de significar
    qualquer coisa.
    """
    for nome in ("guardrails.toml", "pii.toml"):
        with (raiz / "quality" / nome).open("rb") as fh:
            dados = tomllib.load(fh)
        versao = dados["meta"]["versao"]
        assert re.fullmatch(r"\d+\.\d+\.\d+", versao), (
            f"quality/{nome}: versão {versao!r} não é semver — sem isso não há como "
            "referenciar uma revisão específica da política"
        )


# -----------------------------------------------------------------------------
# CITATION.cff
# -----------------------------------------------------------------------------


def test_citacao_carrega_os_campos_que_a_tornam_util(raiz: Path) -> None:
    cff = _cff(raiz)
    obrigatorios = ("cff-version", "message", "title", "authors", "abstract", "keywords", "license")
    faltando = [campo for campo in obrigatorios if not cff.get(campo)]
    assert not faltando, f"CITATION.cff sem os campos: {faltando}"

    assert re.fullmatch(r"1\.\d+\.\d+", str(cff["cff-version"])), (
        f"cff-version {cff['cff-version']!r} não segue a forma 1.x.y exigida pelo CFF"
    )
    assert cff["message"], "o campo 'message' é o que a interface do GitHub exibe ao citar"
    assert len(cff["keywords"]) >= 10, (
        "a lista de palavras-chave está curta demais para que o trabalho seja "
        "encontrado por quem pesquisa governança de dados"
    )


def test_citacao_nao_tem_valor_nulo(raiz: Path) -> None:
    """Regressão: comentário YAML dentro de item de lista gera entrada `null`.

    O arquivo continua sendo YAML válido, o GitHub não reclama, e a lista passa a
    ter um elemento vazio. Foi exatamente o defeito da primeira versão escrita à
    mão.
    """

    def procurar(no, caminho: str = "") -> list[str]:
        if no is None:
            return [caminho or "<raiz>"]
        if isinstance(no, dict):
            return [x for k, v in no.items() for x in procurar(v, f"{caminho}.{k}")]
        if isinstance(no, list):
            return [x for indice, item in enumerate(no) for x in procurar(item, f"{caminho}[{indice}]")]
        return []

    nulos = procurar(_cff(raiz))
    assert not nulos, f"CITATION.cff tem valor nulo em: {', '.join(nulos)}"


def test_citacao_identifica_a_titular_e_nao_um_terceiro(raiz: Path) -> None:
    """A autoria principal é da titular; o mantenedor entra como contato.

    Aqui há uma tensão real que o teste documenta em vez de esconder: a licença
    do código é de quem mantém o repositório, e a autoria do material é da Diana.
    Os dois aparecem no arquivo, em campos diferentes, porque confundir os dois
    seria atribuir a ela a responsabilidade técnica por um pipeline que ela não
    escreveu — e atribuir a quem mantém a autoria de um conteúdo que não é seu.
    """
    cff = _cff(raiz)
    primeira = cff["authors"][0]
    assert primeira["family-names"] == "Santos de Melo"
    assert primeira["given-names"] == "Diana"

    assert cff["contact"], "sem 'contact', a mensagem de citação não tem destinatário"


def test_palavras_chave_cobrem_a_linha_de_pesquisa(raiz: Path) -> None:
    """O trabalho precisa ser encontrável por quem pesquisa o tema do usuário.

    Governança de dados e transparência para contabilidade pública não é uma
    analogia decorativa do README: é a razão pela qual as três propriedades deste
    projeto (atestação byte a byte, salvaguarda como código verificável e
    inventário de dado pessoal com linha de base) existem. Se as palavras-chave
    não as mencionam, o vínculo existe só para quem já leu `docs/`.
    """
    texto = " ".join(_cff(raiz)["keywords"]).lower()
    ausentes = [termo for termo in TERMOS_DA_LINHA_DE_PESQUISA if termo not in texto]
    assert not ausentes, f"keywords do CITATION.cff sem: {ausentes}"


# -----------------------------------------------------------------------------
# Marcadores de publicação
# -----------------------------------------------------------------------------


def test_marcadores_de_publicacao_estao_dentro_da_lista_conhecida(raiz: Path) -> None:
    """Nenhum arquivo além dos previstos pode conter marcador de publicação.

    Um marcador esquecido em um link de badge ou em uma URL de workflow não
    quebra nada: o repositório publica e o link fica apontando para lugar nenhum.
    Este teste transforma esse silêncio em falha.
    """
    com_marcador = {
        relativo
        for relativo, texto in _todos_os_textos(raiz).items()
        if any(marcador in texto for marcador in MARCADORES)
    }
    inesperados = com_marcador - ARQUIVOS_COM_MARCADOR_DESCONHECIDO - ARQUIVOS_QUE_DECLARAM_O_MARCADOR
    assert not inesperados, (
        "estes arquivos passaram a conter marcador de publicação e não estão "
        f"declarados no teste: {sorted(inesperados)}"
    )
    listas = (
        ARQUIVOS_COM_MARCADOR_DESCONHECIDO,
        ARQUIVOS_QUE_DECLARAM_O_MARCADOR,
    )
    assert sum(len(lista) for lista in listas) == len(set().union(*listas)), (
        "um arquivo não pode estar em duas listas de marcadores ao mesmo tempo"
    )
    assert com_marcador, (
        "nenhum marcador de publicação encontrado: ou a publicação já foi feita, "
        "ou a varredura deixou de ler o repositório — e as duas coisas exigem "
        "revisar este teste em vez de deixá-lo passar"
    )


def test_o_script_de_publicacao_cobre_todos_os_marcadores(raiz: Path) -> None:
    """O script que publica precisa conhecer todos os marcadores que existem.

    Um marcador que o script não substitui vira um link quebrado no repositório
    publicado, e ninguém percebe porque a publicação termina com sucesso.
    """
    script = _ler(raiz, "scripts/publicar-no-github.ps1")
    ausentes = [marcador for marcador in MARCADORES if f"'{marcador}'" not in script]
    assert not ausentes, f"publicar-no-github.ps1 não substitui: {ausentes}"


def test_a_substituicao_de_marcadores_nao_corrompe_o_proprio_script(raiz: Path) -> None:
    """A etapa que substitui marcadores não pode destruir o script que a executa.

    Duas invariantes foram quebradas na primeira publicação real, e nenhuma das
    duas aparecia antes dela:

    1. a substituição gravava todo arquivo com `UTF8Encoding($false)`, isto é,
       sem BOM, e apagava o próprio BOM ao substituir o marcador que o script
       continha — o script deixou de rodar no Windows PowerShell 5.1
       (ver `docs/adr/0008-codificacao-de-arquivo.md`);
    2. a substituição trocava `SEU-USUARIO` pelo handle dentro da própria tabela
       de marcadores; a partir dali o script substituía o handle, e o marcador
       ficava para trás nos arquivos que ainda o continham.

    Este teste lê o texto do script em vez de executá-lo: é a única forma de
    conferir a lógica de publicação sem montar um molde e sem tocar na rede.
    """
    script = _ler(raiz, "scripts/publicar-no-github.ps1")
    inicio = script.index("$substituicoes = @(")
    # O recorte termina no início da linha que chama `normalizar_eol.py`, e não no
    # meio dela: a etapa é um conjunto de linhas inteiras.
    fim = script.rindex("\n", inicio, script.index("normalizar_eol.py", inicio))
    # As invariantes são sobre o que o código faz, e não sobre o que o comentário
    # acima dele diz: o comentário que explica o defeito antigo contém o texto do
    # defeito, e faria este teste reprovar por citar o próprio erro.
    etapa = "\n".join(
        linha for linha in script[inicio:fim].splitlines() if not linha.lstrip().startswith("#")
    )
    assert "WriteAllText" in etapa, (
        "a etapa de substituição mudou de forma e este teste perdeu o alvo: "
        "revise as invariantes abaixo contra o novo código"
    )
    assert "UTF8Encoding($false)" not in etapa, (
        "a substituição grava sem BOM: ela apaga o BOM dos .ps1, que é a forma "
        "canônica desses arquivos no repositório"
    )
    assert "$tinhaBom" in etapa and "ReadAllBytes" in etapa, (
        "a substituição precisa decidir o BOM pelos bytes originais do arquivo"
    )
    assert "$PSCommandPath" in etapa, (
        "a substituição precisa excluir o próprio script; sem isso a primeira "
        "execução reescreve a tabela de marcadores e a publicação fica pela metade"
    )


def test_o_script_de_publicacao_nao_cria_repositorio_publico_por_padrao(raiz: Path) -> None:
    """Privado é o padrão, e o teste garante que continue sendo.

    O material publica o nome e o telefone profissional de uma pessoa real e o
    calendário editorial dela. Tornar isso público é uma decisão consciente, com
    revisão de `manifest/inventario-pii.json` — não o resultado de um parâmetro
    com valor padrão mal escolhido.
    """
    script = _ler(raiz, "scripts/publicar-no-github.ps1")
    assert "[switch]$Publico" in script, "o parâmetro de visibilidade mudou de forma ou de nome"
    assert "$visibilidade = if ($Publico) { '--public' } else { '--private' }" in script, (
        "a escolha de visibilidade do repositório deixou de ser explícita"
    )


# -----------------------------------------------------------------------------
# Os portões são realmente executados
# -----------------------------------------------------------------------------


def test_a_ci_executa_os_quatro_portoes(raiz: Path) -> None:
    fluxos = sorted((raiz / ".github" / "workflows").glob("*.y*ml"))
    assert fluxos, "não há workflow de integração contínua em .github/workflows/"
    ci = "\n".join(caminho.read_text(encoding="utf-8") for caminho in fluxos)
    ausentes = [script for script in PORTOES if script not in ci]
    assert not ausentes, f"a integração contínua não executa: {ausentes}"


def test_a_ci_confere_o_manifesto_com_ferramenta_de_terceiro(raiz: Path) -> None:
    """`sha256sum -c` é o que impede o manifesto de virar formato proprietário.

    Um manifesto verificado apenas pelo próprio gerador comprova que o gerador
    concorda consigo mesmo. A verificação por uma ferramenta que não conhece as
    regras deste projeto é o que faz dele uma atestação.
    """
    ci = _ler(raiz, ".github/workflows/ci.yml")
    assert "sha256sum -c manifest/artefatos.sha256" in ci, (
        "a verificação independente do manifesto saiu da integração contínua"
    )


def test_o_caminho_local_cobre_os_mesmos_portoes_que_a_ci(raiz: Path) -> None:
    """O atalho de Windows e a CI não podem divergir.

    É a divergência mais fácil de não perceber: o desenvolvedor roda o atalho
    local, que passa, e descobre na CI que um portão que só existe lá reprovou.
    """
    local = _ler(raiz, "scripts/verificar-tudo.ps1")
    ausentes = [script for script in PORTOES if script not in local]
    assert not ausentes, f"scripts/verificar-tudo.ps1 não executa: {ausentes}"


def test_o_makefile_cobre_os_mesmos_portoes_que_a_ci(raiz: Path) -> None:
    makefile = _ler(raiz, "Makefile")
    ausentes = [script for script in PORTOES if script not in makefile]
    assert not ausentes, f"Makefile não executa: {ausentes}"
    assert "verificar: eol conteudo pii manifesto" in makefile, (
        "o alvo `verificar` deixou de encadear todos os portões"
    )


# -----------------------------------------------------------------------------
# Estrutura declarada
# -----------------------------------------------------------------------------


def test_os_geradores_da_raiz_estao_declarados_como_modulos(raiz: Path) -> None:
    """Os scripts ficam na raiz por decisão registrada no ADR 0001.

    A decisão é manter — mas declarar, para que um empacotamento futuro não
    descubra os arquivos por acidente.
    """
    with (raiz / "pyproject.toml").open("rb") as fh:
        config = tomllib.load(fh)
    modulos = set(config["tool"]["setuptools"]["py-modules"])
    assert {"gerar_agenda", "gerar_imagens", "preparar_site"} <= modulos, (
        f"py-modules incompleto: {sorted(modulos)}"
    )


@pytest.mark.parametrize(
    "caminho",
    [
        "docs/governanca-de-dados.md",
        "docs/contexto-de-pesquisa.md",
        "docs/reprodutibilidade.md",
        "docs/portoes-de-qualidade.md",
        "docs/catalogo-de-artefatos.md",
        "docs/arquitetura.md",
        "docs/roadmap.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "GOVERNANCE.md",
        "CODE_OF_CONDUCT.md",
        "CHANGELOG.md",
    ],
)
def test_documentos_de_governanca_existem(raiz: Path, caminho: str) -> None:
    arquivo = raiz / caminho
    assert arquivo.is_file(), f"{caminho} desapareceu"
    assert len(arquivo.read_text(encoding="utf-8")) > 1200, (
        f"{caminho} ficou pequeno demais para ser o documento que o repositório aponta"
    )


def test_os_adrs_referenciados_pela_documentacao_existem(raiz: Path) -> None:
    """Link quebrado em ADR é pior que link quebrado em README.

    Quem abre um ADR está procurando o motivo de uma decisão já tomada. Não
    encontrar o registro faz a decisão parecer arbitrária — e é justamente isso
    que um ADR existe para impedir.
    """
    diretorio = raiz / "docs" / "adr"
    existentes = {caminho.name for caminho in diretorio.glob("*.md")}
    referenciados: set[str] = set()
    padrao = re.compile(r"(\d{4}-[a-z0-9-]+\.md)")
    for arquivo in [
        *list(diretorio.glob("*.md")),
        raiz / "README.md",
        raiz / "CONTRIBUTING.md",
        raiz / "GOVERNANCE.md",
        raiz / "docs" / "arquitetura.md",
        raiz / "docs" / "roadmap.md",
    ]:
        if not arquivo.is_file():
            continue
        for nome in padrao.findall(arquivo.read_text(encoding="utf-8")):
            if nome[:4].isdigit():
                referenciados.add(nome)

    quebrados = sorted(referenciados - existentes)
    assert not quebrados, f"ADRs citados na documentação mas inexistentes: {quebrados}"
    assert len(existentes) >= 6, f"só há {len(existentes)} ADRs — a série foi truncada?"


# -----------------------------------------------------------------------------
# Codificação de arquivo
# -----------------------------------------------------------------------------

BOM_UTF8 = b"\xef\xbb\xbf"

EXTENSOES_BINARIAS = {".png", ".jpg", ".jpeg", ".ico", ".woff", ".woff2", ".ttf", ".pyc"}
DIRETORIOS_IGNORADOS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".vercel"}


def test_scripts_powershell_tem_bom_utf8(raiz: Path) -> None:
    """Um `.ps1` sem BOM não roda no Windows PowerShell 5.1.

    Essa versão lê `.ps1` em UTF-8 **sem** BOM usando a página de código ANSI.
    Aí um acento se parte em dois caracteres, e o byte que sobra é, para o
    tokenizador da linguagem, um **delimitador de string**: o `Ó` de
    `REPOSITÓRIO` abriu uma string que ninguém tinha aberto, e o script passou a
    ser lido como texto até a próxima aspa — erro de parse relatado 180 linhas
    depois da causa. Foi assim que este repositório quase ficou com um script de
    publicação que não publicava. Ver `docs/adr/0008-codificacao-de-arquivo.md`.
    """
    scripts = sorted((raiz / "scripts").glob("*.ps1"))
    assert scripts, "nenhum `.ps1` encontrado em scripts/ — a varredura está errada"

    sem_bom = [caminho.name for caminho in scripts if not caminho.read_bytes().startswith(BOM_UTF8)]
    assert not sem_bom, (
        f"sem BOM UTF-8: {sem_bom}. Sem o BOM, o Windows PowerShell 5.1 leria esses "
        "arquivos na página de código ANSI e todo caractere acentuado dentro de uma "
        "string viraria um delimitador de string."
    )


def test_arquivo_de_texto_fora_do_powershell_nao_tem_bom(raiz: Path) -> None:
    """O BOM é exceção declarada para `.ps1`, e não um costume geral.

    Fora do PowerShell, os três bytes do BOM são conteúdo: eles deslocam a
    primeira linha do arquivo e aparecem como caractere invisível em toda
    varredura de texto. O portão 1 é o caso concreto — as exceções de negação são
    ancoradas com `^`, e uma âncora que não casa mais devolve "nada encontrado",
    que é indistinguível de "está tudo certo".
    """
    com_bom: list[str] = []
    for caminho in raiz.rglob("*"):
        if not caminho.is_file() or caminho.suffix.lower() in EXTENSOES_BINARIAS:
            continue
        relativo = caminho.relative_to(raiz)
        if any(parte in DIRETORIOS_IGNORADOS for parte in relativo.parts):
            continue
        if caminho.suffix.lower() == ".ps1":
            continue
        if caminho.read_bytes().startswith(BOM_UTF8):
            com_bom.append(relativo.as_posix())

    assert not com_bom, (
        f"arquivos com BOM UTF-8 sem necessidade declarada: {com_bom}. A única exceção "
        "prevista é `.ps1` (ADR 0008); nos demais, o BOM é conteúdo e desloca a primeira linha."
    )


# -----------------------------------------------------------------------------
# Fim de linha declarado no `.gitattributes`
# -----------------------------------------------------------------------------


def _atributos_finais(caminho: str, regras: list[tuple[str, dict[str, str]]]) -> dict[str, str]:
    """Aplica o `.gitattributes` na ordem do arquivo, como o Git faz.

    Ganha a última regra que casa — não a mais específica. É esse detalhe que
    torna `* text=auto` perigoso: ele casa com tudo e, por ser a primeira linha,
    cede para qualquer regra posterior; o arquivo que não tem regra posterior
    fica com `text=auto` e **sem** `eol`, que é exatamente onde o defeito mora.
    """
    resultado: dict[str, str] = {}
    for padrao, atributos in regras:
        if padrao.startswith("!") or not _casa_padrao(padrao, caminho):
            continue
        if "binary" in atributos:
            # `binary` é o atalho de `-text -diff -merge`; para este teste o que
            # importa é o `-text`, que tira o arquivo da exigência de `eol`.
            atributos = {**atributos, "-text": ""}
        resultado.update(atributos)
    return resultado


def _casa_padrao(padrao: str, caminho: str) -> bool:
    if padrao.endswith("/"):
        return caminho.startswith(padrao)
    if "/" not in padrao:
        return fnmatch.fnmatchcase(Path(caminho).name, padrao)
    # Em `.gitattributes` o `*` não atravessa `/`, então `fnmatch` não serve aqui.
    expressao = ""
    indice = 0
    while indice < len(padrao):
        caractere = padrao[indice]
        if padrao.startswith("**", indice):
            expressao += ".*"
            indice += 2
            continue
        if caractere == "*":
            expressao += "[^/]*"
        elif caractere == "?":
            expressao += "[^/]"
        else:
            expressao += re.escape(caractere)
        indice += 1
    return re.fullmatch(expressao, caminho) is not None


def _regras_do_gitattributes(raiz: Path) -> list[tuple[str, dict[str, str]]]:
    regras: list[tuple[str, dict[str, str]]] = []
    for linha in (raiz / ".gitattributes").read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        partes = linha.split()
        atributos: dict[str, str] = {}
        for parte in partes[1:]:
            chave, _, valor = parte.partition("=")
            atributos[chave] = valor
        regras.append((partes[0], atributos))
    return regras


def test_todo_arquivo_de_texto_tem_fim_de_linha_declarado(raiz: Path) -> None:
    """Fim de linha implícito é manifesto quebrado no clone do próximo.

    `* text=auto` só normaliza dentro do Git. Na cópia de trabalho, o que decide
    é o `core.autocrlf` da máquina — e o padrão do Git para Windows é `true`. Um
    arquivo de texto sem `eol` explícito, portanto, tem bytes diferentes conforme
    quem clona: quem escreveu via LF, quem clonou no Windows recebe CRLF. O portão
    3 atesta byte a byte, e o manifesto é o argumento de integridade deste
    repositório; um clone divergente o derruba sem que ninguém tenha editado nada.

    O defeito já existiu uma vez, e só apareceu quando este repositório foi
    submetido a um `git init` de verdade: `site/.vercelignore` herdava
    `text=auto`, e o Git avisou que trocaria LF por CRLF na próxima leitura. Este
    teste confere as duas metades — que todo arquivo atestado tenha `eol`
    declarado, e que o que está declarado seja o que está no disco.
    """
    regras = _regras_do_gitattributes(raiz)
    assert regras, "`.gitattributes` sem nenhuma regra — a leitura está errada"

    entradas = json.loads((raiz / "manifest" / "artefatos.json").read_text(encoding="utf-8"))["entradas"]
    caminhos = sorted(
        entrada["caminho"] if isinstance(entrada, dict) else str(entrada) for entrada in entradas
    )
    assert len(caminhos) >= 100, f"só {len(caminhos)} arquivos atestados — a leitura do manifesto está errada"

    sem_declaracao: list[str] = []
    divergentes: list[str] = []
    for relativo in caminhos:
        atributos = _atributos_finais(relativo, regras)
        if "-text" in atributos:
            continue
        eol = atributos.get("eol")
        if eol is None:
            sem_declaracao.append(relativo)
            continue
        conteudo = (raiz / relativo).read_bytes()
        if eol == "lf" and b"\r" in conteudo:
            divergentes.append(f"{relativo} (declarado lf, tem CR no disco)")
        elif eol == "crlf" and b"\n" in conteudo.replace(b"\r\n", b""):
            divergentes.append(f"{relativo} (declarado crlf, tem LF solto no disco)")

    assert not sem_declaracao, (
        f"arquivos atestados sem `eol` declarado no `.gitattributes`: {sem_declaracao}. "
        "Sem `eol` explícito, o `core.autocrlf=true` (padrão no Windows) grava bytes "
        "diferentes no clone e o manifesto deixa de conferir."
    )
    assert not divergentes, f"fim de linha no disco diverge do declarado: {divergentes}"
