"""Fixtures compartilhadas.

Os testes falam a linguagem do projeto (raiz, agenda, kit, portões), não a
linguagem de pytest. Isso mantém cada teste legível como uma afirmação sobre o
material que a Diana publica.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent

# `scripts/` precisa estar no caminho de importação para que os verificadores
# sejam exercitados como módulos, sem transformar o diretório em pacote.
for caminho in (RAIZ, RAIZ / "scripts"):
    if str(caminho) not in sys.path:
        sys.path.insert(0, str(caminho))


def ler(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def raiz() -> Path:
    assert RAIZ.is_dir(), f"raiz do repositório não encontrada: {RAIZ}"
    return RAIZ


@pytest.fixture(scope="session")
def agenda_md(raiz: Path) -> str:
    return ler(raiz / "Agenda-Diaria.md")


@pytest.fixture(scope="session")
def agenda_html(raiz: Path) -> str:
    return ler(raiz / "Agenda-Diaria.html")


@pytest.fixture(scope="session")
def kit_md(raiz: Path) -> str:
    return ler(raiz / "Kit-Instagram-Psicanalise-Maes-Atipicas.md")


@pytest.fixture(scope="session")
def posts_txt(raiz: Path) -> str:
    return ler(raiz / "Posts-Prontos-Para-Publicar.txt")


@pytest.fixture(scope="session")
def config_guardrails(raiz: Path) -> dict:
    with (raiz / "quality" / "guardrails.toml").open("rb") as fh:
        return tomllib.load(fh)


@pytest.fixture(scope="session")
def config_pii(raiz: Path) -> dict:
    with (raiz / "quality" / "pii.toml").open("rb") as fh:
        return tomllib.load(fh)


@pytest.fixture(scope="session")
def inventario_pii(raiz: Path) -> dict:
    import json

    return json.loads(ler(raiz / "manifest" / "inventario-pii.json"))


@pytest.fixture(scope="session")
def dias_do_ciclo() -> tuple[dict, ...]:
    import ciclo

    return ciclo.dias()
