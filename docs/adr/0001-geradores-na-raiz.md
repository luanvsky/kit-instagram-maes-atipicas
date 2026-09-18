# ADR 0001 — Manter os geradores na raiz do repositório

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: organização do repositório no momento do registro no GitHub

## Contexto

O repositório nasceu como entrega de conteúdo: quatro documentos, três scripts
Python (`gerar_agenda.py`, `gerar_imagens.py`, `preparar_site.py`), a pasta
`imagens/` com 46 PNGs e a pasta `site/` com o build publicado.

A convenção de projetos Python — e o reflexo de qualquer pessoa treinada nela —
é mover o código para um pacote (`src/kit_maes_atipicas/` ou similar) e deixar a
raiz apenas com metadados. Aplicar essa convenção seria "arrumar" o repositório.

## Problema

Os três scripts usam `BASE = dirname(__file__)` e escrevem em caminhos relativos
à raiz: `imagens/*.png` e `site/*.html`. A usuária final — a titular do serviço,
que não é programadora — executa `python gerar_imagens.py` a partir desta pasta
para regenerar as artes quando muda um texto. Ela faz isso hoje, e o fluxo é o
que ela conhece.

Mover os scripts para dentro de um pacote quebraria esse fluxo e exigiria dela
adotar `python -m kit_maes_atipicas.gerar_imagens`, entender o que é um módulo
executável e conviver com dois `sys.path` diferentes. O ganho seria estético.

## Decisão

Os três geradores **permanecem na raiz**, declarados em
[`pyproject.toml`](../../pyproject.toml) como `py-modules`. O código novo — o que
dá suporte a testes, verificação e linha de comando — vive em `scripts/`, que é
uma pasta técnica sem pretensão de virar pacote distribuível.

```
raiz/                      ← geradores: interface da usuária
├── gerar_agenda.py
├── gerar_imagens.py
├── preparar_site.py
scripts/                   ← ferramentas de engenharia: interface dos testes
├── ciclo.py
├── verificar_conteudo.py
├── verificar_pii.py
├── gerar_manifesto.py
├── entregar-do-dia.py
tests/
```

A separação não é por tipo de arquivo, é por **público**: o que a titular executa
fica na raiz; o que a equipe de engenharia executa fica em `scripts/`.

## Consequências

**Positivas**

- O fluxo de trabalho da titular não muda. Nada do que ela já sabia fazer deixou
  de funcionar.
- A barreira de contribuição é baixa: quem abre o repositório vê os comandos
  documentados no `README` e consegue rodá-los imediatamente.
- `pyproject.toml` com `py-modules` é suficiente; não é preciso um layout de
  pacote publicado no PyPI, que este projeto nunca terá.

**Negativas**

- O `sys.path` é sutil. `python scripts/x.py` coloca `scripts/` no caminho, e não
  a raiz — por isso `scripts/ciclo.py` insere a raiz explicitamente para importar
  `gerar_agenda`. Está documentado no próprio arquivo.
- A raiz tem nove arquivos onde poderia ter quatro menos. Para um repositório de
  conteúdo, é um custo aceitável.

## Alternativas descartadas

1. **Mover tudo para `src/`.** Refatoração grande, sem ganho funcional, com
   quebra do fluxo da usuária. Descartada pelo critério "não quebre o que já
   funciona para satisfazer convenção".
2. **Manter na raiz e criar shims em `src/`.** Dois lugares para a mesma coisa;
   a divergência entre eles é questão de tempo.
3. **Transformar em pacote com CLI instalável.** Complexidade de empacotamento e
   publicação para uma ferramenta de uso estritamente local.

## Verificação

`tests/test_artefatos.py::test_gerador_de_agenda_e_deterministico` e
`test_manifesto_confere_com_os_artefatos` provam que os geradores continuam
produzindo exatamente os artefatos publicados a partir da raiz.
