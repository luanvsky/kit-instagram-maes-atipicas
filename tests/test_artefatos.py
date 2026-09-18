"""Integridade dos artefatos: imagens, espelho publicado e reprodutibilidade.

Três perguntas que este arquivo responde
----------------------------------------
1. Toda imagem citada na agenda existe de fato? Um nome de arquivo errado no
   roteiro só aparece na hora de publicar — e aí já é tarde.
2. O que está publicado é o que foi aprovado? O site é um espelho do material;
   aqui se verifica que o espelho não divergiu da fonte.
3. O gerador é determinístico? Se rodar de novo produzir outro arquivo, o
   material publicado deixa de ser reproduzível — e a auditoria, impossível.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

DOCUMENTOS_ESSENCIAIS = [
    "Agenda-Diaria.md",
    "Agenda-Diaria.html",
    "Kit-Instagram-Psicanalise-Maes-Atipicas.md",
    "Posts-Prontos-Para-Publicar.txt",
    "COMEÇAR-AQUI.txt",
    "galeria.html",
    "foto-perfil.jpg",
]

VERTICAIS = ("story-", "reel-")
PREVIA = "00-PREVIEW-"


def sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def imagens_citadas_no_markdown(agenda_md: str) -> set[str]:
    """Nomes de arquivo entre crases na linha de imagens de cada dia."""
    citadas: set[str] = set()
    for linha in agenda_md.splitlines():
        if linha.startswith("**Imagens:**"):
            citadas.update(re.findall(r"`([^`]+)`", linha))
    return citadas


# ---------------------------------------------------------------------------
# 1. Imagens
# ---------------------------------------------------------------------------
def test_documentos_essenciais_existem(raiz: Path) -> None:
    for nome in DOCUMENTOS_ESSENCIAIS:
        caminho = raiz / nome
        assert caminho.exists(), f"documento essencial ausente: {nome}"
        assert caminho.stat().st_size > 0, f"documento essencial vazio: {nome}"


def test_imagens_da_agenda_existem(raiz: Path, agenda_md: str) -> None:
    citadas = imagens_citadas_no_markdown(agenda_md)
    assert len(citadas) >= 20, f"poucas imagens citadas ({len(citadas)}): a agenda perdeu referências?"
    ausentes = sorted(nome for nome in citadas if not (raiz / "imagens" / nome).exists())
    assert not ausentes, f"imagens citadas na agenda e ausentes em imagens/: {ausentes}"


def test_imagens_da_agenda_existem_na_copia_publicada(raiz: Path, agenda_md: str) -> None:
    """A página publicada aponta para `imagens/`; a cópia precisa estar lá também."""
    citadas = imagens_citadas_no_markdown(agenda_md)
    ausentes = sorted(nome for nome in citadas if not (raiz / "site" / "imagens" / nome).exists())
    assert not ausentes, f"imagens que quebrariam na página publicada: {ausentes}"


def test_todo_dia_tem_pelo_menos_uma_imagem(dias_do_ciclo: tuple[dict, ...]) -> None:
    for dia in dias_do_ciclo:
        assert dia["imagens"], f"dia {dia['dia']} sem imagem indicada"


def test_previas_nao_vazam_para_o_site(raiz: Path) -> None:
    """As folhas de pré-visualização são material de trabalho, não peça publicada."""
    publicadas = [p.name for p in (raiz / "site" / "imagens").iterdir() if p.name.startswith(PREVIA)]
    assert not publicadas, f"prévias de trabalho publicadas no site: {publicadas}"


def test_contagem_de_artes(raiz: Path) -> None:
    artes = sorted((raiz / "imagens").glob("*.png"))
    publicadas = sorted((raiz / "site" / "imagens").glob("*.png"))
    assert len(artes) == 46, f"esperado 46 PNG em imagens/, encontrado {len(artes)}"
    assert len(publicadas) == 40, f"esperado 40 PNG publicados, encontrado {len(publicadas)}"
    assert len(artes) - len(publicadas) == 6, "as 6 prévias de trabalho são a diferença esperada"


@pytest.mark.parametrize("pasta", ["imagens", "site/imagens"])
def test_pngs_sao_rgb_e_sem_metadados_de_camera(raiz: Path, pasta: str) -> None:
    """Nenhuma peça pode carregar EXIF.

    Não é preciosismo: EXIF de celular pode conter coordenadas de GPS e modelo
    do aparelho. Em material sobre maternidade atípica, um dado de localização
    vazado é risco concreto para quem aparece ou frequenta o perfil.
    """
    for caminho in sorted((raiz / pasta).glob("*.png")):
        with Image.open(caminho) as imagem:
            assert imagem.mode == "RGB", f"{caminho.name}: modo {imagem.mode}, esperado RGB"
            assert len(imagem.getexif()) == 0, f"{caminho.name}: contém metadados EXIF"


def test_pecas_verticais_tem_proporcao_de_story(raiz: Path) -> None:
    """Stories e reels em 1080x1920. Fora disso, ou corta ou fica com tarja."""
    for caminho in sorted((raiz / "imagens").glob("*.png")):
        if caminho.name.startswith(VERTICAIS):
            with Image.open(caminho) as imagem:
                assert imagem.size == (1080, 1920), f"{caminho.name}: {imagem.size}, esperado (1080, 1920)"


def test_pecas_de_feed_tem_largura_padrao(raiz: Path) -> None:
    """Peças de feed precisam ter 1080 de largura para não perder nitidez."""
    for caminho in sorted((raiz / "imagens").glob("*.png")):
        if caminho.name.startswith(VERTICAIS) or caminho.name.startswith(PREVIA):
            continue
        with Image.open(caminho) as imagem:
            assert imagem.width == 1080, f"{caminho.name}: largura {imagem.width}, esperado 1080"


def test_previas_seguem_convencao_de_nome(raiz: Path) -> None:
    previas = sorted(p.name for p in (raiz / "imagens").glob(f"{PREVIA}*.png"))
    assert len(previas) == 6, f"esperado 6 prévias, encontrado {len(previas)}: {previas}"


# ---------------------------------------------------------------------------
# 2. Espelho publicado
# ---------------------------------------------------------------------------
def test_kit_publicado_e_igual_a_fonte(raiz: Path) -> None:
    """O texto do site não é uma segunda versão: é a mesma, byte a byte."""
    assert sha256(raiz / "Kit-Instagram-Psicanalise-Maes-Atipicas.md") == sha256(raiz / "site" / "kit.md"), (
        "site/kit.md divergiu da fonte: alguém editou a cópia em vez do original"
    )


def test_posts_publicados_sao_iguais_a_fonte(raiz: Path) -> None:
    assert sha256(raiz / "Posts-Prontos-Para-Publicar.txt") == sha256(raiz / "site" / "posts.txt"), (
        "site/posts.txt divergiu da fonte"
    )


def test_agenda_publicada_preserva_os_21_dias(raiz: Path) -> None:
    """A cópia passa por tratamento de tema; o conteúdo tem de sobreviver inteiro."""
    publicada = (raiz / "site" / "agenda.html").read_text(encoding="utf-8")
    marcadores = re.findall(r'class="n">Dia (\d+)<', publicada)
    assert [int(n) for n in marcadores] == list(range(1, 22))
    assert "wa.me/5579998169562" in publicada


def test_agenda_publicada_fica_fora_do_google(raiz: Path) -> None:
    """Decisão de privacidade: a agenda é ferramenta de trabalho, não página pública."""
    publicada = (raiz / "site" / "agenda.html").read_text(encoding="utf-8")
    assert "noindex" in publicada


def test_robots_bloqueia_a_area_de_trabalho(raiz: Path) -> None:
    robots = (raiz / "site" / "robots.txt").read_text(encoding="utf-8")
    for alvo in ("/agenda", "/galeria", "/trabalho", "/kit.md", "/posts.txt"):
        assert f"Disallow: {alvo}" in robots, f"robots.txt não bloqueia {alvo}"
    assert "Allow: /" in robots, "robots.txt precisa liberar a página pública"


def test_pagina_publica_e_indexavel(raiz: Path) -> None:
    """O oposto da agenda: a página de apresentação precisa ser encontrada."""
    indice = (raiz / "site" / "index.html").read_text(encoding="utf-8")
    assert "noindex" not in indice
    assert "wa.me/5579998169562" in indice


def test_foto_de_perfil_esta_disponivel(raiz: Path) -> None:
    assert (raiz / "site" / "foto-perfil.jpg").stat().st_size > 0


# ---------------------------------------------------------------------------
# 3. Reprodutibilidade
# ---------------------------------------------------------------------------
def test_gerador_de_agenda_e_deterministico(raiz: Path, tmp_path: Path) -> None:
    """Rodar o gerador de novo produz exatamente o mesmo arquivo.

    Sem isso, "o material aprovado" e "o material publicado" podem divergir sem
    que ninguém perceba, e a auditoria perde o objeto: não há como recomputar o
    que foi aprovado. Determinismo aqui é condição de verificabilidade.
    """
    copia = tmp_path / "gerar_agenda.py"
    copia.write_bytes((raiz / "gerar_agenda.py").read_bytes())
    resultado = subprocess.run(
        [sys.executable, str(copia)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultado.returncode == 0, f"o gerador falhou:\n{resultado.stderr}"

    for nome in ("Agenda-Diaria.md", "Agenda-Diaria.html"):
        gerado = tmp_path / nome
        assert gerado.exists(), f"o gerador não produziu {nome}"
        assert sha256(gerado) == sha256(raiz / nome), (
            f"{nome} versionado difere do que o gerador produz agora. "
            "Rode `python gerar_agenda.py` e versione o resultado."
        )


def test_manifesto_confere_com_os_artefatos(raiz: Path) -> None:
    """O manifesto é a prova de integridade; ele precisa fechar com o disco."""
    import gerar_manifesto as gm

    entradas = gm.coletar(raiz)
    assert len(entradas) > 100, f"manifesto cobrindo poucos arquivos: {len(entradas)}"
    assert gm.verificar(entradas, raiz) == 0


def test_manifesto_cobre_imagens_e_site(raiz: Path) -> None:
    import json

    manifesto = json.loads((raiz / "manifest" / "artefatos.json").read_text(encoding="utf-8"))
    caminhos = [e["caminho"] for e in manifesto["entradas"]]
    assert sum(1 for c in caminhos if c.startswith("imagens/")) == 46
    assert sum(1 for c in caminhos if c.startswith("site/")) >= 40
    assert manifesto["hash_raiz"], "manifesto sem hash raiz não serve para auditoria"


def test_manifesto_nao_tem_arquivo_vazio(raiz: Path) -> None:
    """Arquivo de 0 byte no manifesto é sinal de gravação interrompida."""
    import json

    manifesto = json.loads((raiz / "manifest" / "artefatos.json").read_text(encoding="utf-8"))
    vazios = [e["caminho"] for e in manifesto["entradas"] if e["bytes"] == 0]
    assert not vazios, f"arquivos vazios versionados: {vazios}"
