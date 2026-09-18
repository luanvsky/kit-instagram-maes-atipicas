# Kit Instagram — Mães Atípicas
#
# Atalhos de verificação. Cada alvo corresponde a um portão de qualidade
# descrito em docs/portoes-de-qualidade.md. Nada aqui altera conteúdo: são
# comandos de leitura e de conferência.
#
# Usuários de Windows sem `make` podem rodar `scripts\verificar-tudo.ps1`, que
# executa exatamente os mesmos portões.

PYTHON ?= python

.DEFAULT_GOAL := ajuda
.PHONY: ajuda instalar test lint conteudo pii eol manifesto build sitio verificar tudo limpar

ajuda:  ## lista os alvos disponíveis
	@echo "Alvos disponíveis:"
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

instalar:  ## instala as dependências de execução e de desenvolvimento
	$(PYTHON) -m pip install -r requirements-dev.txt

test:  ## roda a suíte de testes
	$(PYTHON) -m pytest

lint:  ## roda o analisador estático
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

conteudo:  ## portão 1: salvaguardas editoriais e éticas
	$(PYTHON) scripts/verificar_conteudo.py

eol:  ## portão 0: forma canônica de fim de linha (LF)
	$(PYTHON) scripts/normalizar_eol.py

pii:  ## portão 2: inventário de dados pessoais (reprova em dado novo ou crítico)
	$(PYTHON) scripts/verificar_pii.py

manifesto:  ## portão 3: integridade dos artefatos por SHA-256
	$(PYTHON) scripts/gerar_manifesto.py --verificar

build:  ## regenera a agenda (markdown e html) e o site
	$(PYTHON) gerar_agenda.py
	$(PYTHON) preparar_site.py

sitio:  ## regenera as artes do ciclo (46 PNGs)
	$(PYTHON) gerar_imagens.py

verificar: eol conteudo pii manifesto  ## roda os quatro portões de conformidade
	@echo "todos os portões de conformidade passaram"

tudo: lint test verificar  ## roda lint, testes e portões — é o que a CI executa
	@echo "verificação completa concluída"

limpar:  ## remove caches locais de ferramentas
	@$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(c, ignore_errors=True) for c in pathlib.Path('.').rglob('__pycache__')]; [shutil.rmtree(c, ignore_errors=True) for c in ('.pytest_cache', '.ruff_cache')]"
	@echo "caches removidos"
