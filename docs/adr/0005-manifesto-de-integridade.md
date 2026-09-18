# ADR 0005 — Manifesto de integridade por SHA-256

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: como provar que o artefato publicado é o artefato
  aprovado

## Contexto

O repositório tem dois tipos de arquivo com naturezas muito diferentes:

- **Fontes**: três scripts Python, quatro documentos de conteúdo, duas políticas
  em `quality/`, a suíte de testes.
- **Artefatos**: `Agenda-Diaria.md`, `Agenda-Diaria.html`, 46 PNGs em `imagens/`,
  e todo o conteúdo de `site/` — 164 arquivos no total.

Os artefatos são **derivados**. `Agenda-Diaria.html` é escrito por
`gerar_agenda.py`. As 46 artes são escritas por `gerar_imagens.py`. O conteúdo de
`site/` é transformado por `preparar_site.py`.

Uma pergunta aparece a cada atualização: **o que está publicado é o que foi
aprovado?** Sem uma resposta mecânica, ela vira inspeção visual — e a inspeção
visual de 21 dias de agenda é exatamente o tipo de tarefa que ninguém faz bem.

## Problema

Se alguém editar `Agenda-Diaria.html` à mão para corrigir uma vírgula, o arquivo
passa a divergir da fonte que o gera. A próxima execução de `gerar_agenda.py`
apaga a correção. Pior: ninguém vai saber por quê, porque a diferença está
escondida em 77 KB de HTML.

O mesmo vale para uma arte regerada com uma versão diferente da biblioteca de
imagens, para um arquivo de `site/` editado direto em produção, para um PNG
substituído por engano.

## Decisão

Um **manifesto de integridade** versionado, gerado por
[`scripts/gerar_manifesto.py`](../../scripts/gerar_manifesto.py), em dois
formatos:

1. **`manifest/artefatos.sha256`** — 164 linhas no formato `sha256sum -c`, o que
   torna a verificação possível com a ferramenta do sistema operacional, sem
   Python e sem este repositório.
2. **`manifest/artefatos.json`** — o mesmo conteúdo, mais metadados, mais um
   **hash raiz**: o SHA-256 de todas as entradas concatenadas em ordem. É o
   resumo de integridade do conjunto.

O hash raiz é gravado em `manifest/artefatos.json` — o que só é possível porque
`manifest/` é o único diretório excluído da cobertura, por autorreferência. Fora
dele, o hash raiz e o total de bytes **não aparecem em nenhum arquivo
versionado**, nem neste ADR: o manifesto atesta os bytes de todos os demais
arquivos, inclusive dos documentos, então um literal de agregado global ficaria
obsoleto no instante em que fosse salvo. Quando é preciso nomear a versão do
conjunto, o lugar é a mensagem do commit e a anotação da tag — que o manifesto
não atesta e que, por isso, não têm ponto fixo.

### A escolha do formato

O formato `sha256sum -c` foi escolhido deliberadamente em vez de um formato
próprio. Ele é verificável por qualquer pessoa, em qualquer sistema, com uma
ferramenta que já existe. Um formato proprietário de "manifesto" exigiria que
quem audita confiasse no código de quem produziu o manifesto — o que é
exatamente o oposto de uma prova de integridade.

### Exclusões declaradas

O manifesto ignora os diretórios `.git`, `.vercel`, `__pycache__`,
`.pytest_cache`, `.ruff_cache`, `.venv`, `venv` e `manifest/`. Este último por
autorreferência óbvia: um manifesto que se inclui não pode ser verificado.

Também ignora ruído de sincronização do OneDrive (`~$*` e nomes contendo
` (conflito`), que são artefatos do sistema de arquivos e não do projeto.

## Consequências

**Positivas**

- A verificação virou um comando com semântica binária:
  `python scripts/gerar_manifesto.py --verificar` sai com `0` ou `1`.
- A execução da CI falha se qualquer artefato divergir da revisão aprovada.
- O hash raiz serve como **identificador de versão do conteúdo**: uma revisão do
  repositório corresponde a um estado verificável do material publicado, o que é
  a base do argumento de auditabilidade apresentado em
  [`contexto-de-pesquisa.md`](../contexto-de-pesquisa.md).
- A verificação é independente de ferramenta.

**Negativas — e a mais importante**

- O manifesto precisa ser **regerado a cada alteração intencional de artefato**.
  Se isso for esquecido, o resultado é vermelho na CI por um motivo legítimo, e a
  tentação é regenerar sem olhar. O projeto documenta o procedimento correto:
  regerar, **inspecionar a diferença** (`ALTERADO`, `ADICIONADO`, `REMOVIDO`) e
  confirmar que cada linha da diferença corresponde a uma mudança pretendida.
- O manifesto não protege contra alteração do próprio manifesto. É por isso que
  ele é revisado em pull request como qualquer outro arquivo — a assinatura
  externa (Git) é o que dá a garantia, não o SHA-256 por si.
- O manifesto carrega data e hora de geração em seus metadados? **Não.** Isso
  foi decidido de propósito para manter o arquivo determinístico: duas gerações
  do mesmo conteúdo produzem arquivos byte-idênticos, sem diff inútil.

## Verificação

```bash
make manifesto                                   # portão 3
python -m pytest tests/test_artefatos.py -k manifesto
```

Testes associados:

- `test_manifesto_confere_com_os_artefatos` — nenhum drift.
- `test_manifesto_cobre_imagens_e_site` — as pastas derivadas estão cobertas.
- `test_gerador_de_agenda_e_deterministico` — regerar em diretório temporário produz
  resultado byte-idêntico ao publicado.
