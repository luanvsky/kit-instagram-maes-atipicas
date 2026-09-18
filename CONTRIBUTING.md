# Como contribuir

> Obrigado pelo interesse. Este projeto é pequeno, mas tem uma restrição que
> precede todas as outras: **o material é publicado em nome de uma profissional
> real, para pessoas em situação de vulnerabilidade.** Contribuições técnicas são
> bem-vindas; contribuições que enfraqueçam as salvaguardas não são aceitas, por
> melhor que seja a intenção.

---

## Índice

- [Antes de tudo: a regra que não pode ser quebrada](#antes-de-tudo-a-regra-que-não-pode-ser-quebrada)
- [Formas de contribuir](#formas-de-contribuir)
- [Preparar o ambiente](#preparar-o-ambiente)
- [Rodar a verificação](#rodar-a-verificação)
- [Convenções de commit](#convenções-de-commit)
- [Fluxo de pull request](#fluxo-de-pull-request)
- [Receitas: tarefas comuns](#receitas-tarefas-comuns)
- [O que não aceitamos](#o-que-não-aceitamos)

---

## Antes de tudo: a regra que não pode ser quebrada

A autora do conteúdo é **psicanalista**. Não é psicóloga, não tem CRP e não
pratica psicoterapia. A distinção não é vocabular: atribuir a ela um título ou um
registro que ela não possui é exercício irregular de profissão, e o prejuízo recai
sobre ela.

Quatro regras, todas verificadas automaticamente pelo
[portão 1](./docs/portoes-de-qualidade.md):

| # | Regra | Como a CI detecta |
|---|---|---|
| 1 | Nunca escreva "Psicóloga", "CRP", "psicoterapia" ou "tratamento psicológico" | `quality/guardrails.toml`, regras `psicologa`, `crp`, `psicoterapia`, `tratamento_psicologico` |
| 2 | Nunca prometa cura, prazo ou resultado. Nunca "vencer o autismo" | Regras `cura`, `vencer_autismo`, `promessa_de_resultado`, `prazo_terapeutico` |
| 3 | A escuta é da **mãe**, não do filho | Regra `terapia_do_filho` |
| 4 | Nunca use nome, foto ou história de paciente | Regra `exposicao_de_terceiro` |

### Se a sua contribuição for reportada como violação

Leia a mensagem do portão. Ela informa arquivo, linha e trecho. Há três causas
possíveis, e a resposta é diferente para cada uma:

| Diagnóstico | O que fazer |
|---|---|
| A violação é real | Corrija o texto. Foi para isso que o portão existe |
| É uma **negação legítima** ("não sou psicóloga, sou psicanalista") | Provavelmente falta um marcador de negação em `[negacao]`. Abra um PR **adicionando o marcador** e um caso em `NEGACOES_LEGITIMAS` em [`tests/test_guardrails.py`](./tests/test_guardrails.py) |
| É uma **pauta que precisa citar o termo** para explicá-lo | Requer uma exceção em `[[excecoes]]`, com justificativa escrita e `aprovado_em` |

A terceira é a única que exige decisão de quem mantém o repositório. **Não
adicione uma exceção para fazer a CI passar.** Uma exceção é uma afirmação de que
citar aquele termo naquele contexto específico é correto e necessário — se você
não consegue escrever a justificativa, a exceção não é a resposta.

### Sobre a regra 2, especificamente

Nunca relaxe `promessa_de_resultado` ou `prazo_terapeutico`. O material fala com
mães cansadas procurando orientação. Prometer resultado a alguém nessa posição não
é exagero de marketing — é usar a vulnerabilidade de uma pessoa como argumento de
venda.

---

## Formas de contribuir

| Prioridade | Tipo | Onde olhar |
|---|---|---|
| 🔴 Alta | Resolver dívidas registradas | [`docs/roadmap.md`](./docs/roadmap.md) |
| 🟠 Média | Adicionar teste que exponha lacuna em guardrail | [`tests/test_guardrails.py`](./tests/test_guardrails.py) |
| 🟠 Média | Melhorar acessibilidade de `site/index.html` | [D-01](./docs/roadmap.md) |
| 🟡 Baixa | Corrigir documentação, link quebrado, erro de digitação | — |
| 🟡 Baixa | Traduzir a documentação | — |

Contribuições de **conteúdo** (novas pautas, legendas, artes) são decisão da
titular e devem ser discutidas em issue antes de virar PR. Este repositório
aceita contribuição para a **infraestrutura** que produz e verifica o conteúdo.

---

## Preparar o ambiente

Requisitos: **Python 3.11+** e **Git**.

```bash
git clone <url-deste-repositorio>
cd Instagram-Maes-Atipicas

python -m pip install -r requirements-dev.txt
```

Isso instala `Pillow` (única dependência de execução), `pytest` e `ruff`.

Não é necessário instalar o projeto como pacote. Os geradores ficam na raiz por
decisão registrada em [ADR 0001](./docs/adr/0001-geradores-na-raiz.md), e
`pyproject.toml` já resolve os caminhos de importação para os testes.

---

## Rodar a verificação

```bash
make tudo           # lint + testes + os quatro portões — idêntico à CI
```

Ou, individualmente:

```bash
make lint           # ruff check + ruff format --check
make test           # pytest
make conteudo       # portão 1
make pii            # portão 2
make manifesto      # portão 3
```

No Windows, sem `make`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\verificar-tudo.ps1
```

O script executa o mesmo conjunto de comandos da CI — os quatro portões, `ruff
check .`, `ruff format --check .` e `pytest` — e devolve o mesmo código de saída.
Adicione `-Rapido` para pular a suíte enquanto itera apenas em texto.

### Se você editar um `.ps1`

Grave o arquivo em **UTF-8 com BOM**. `.editorconfig` já declara isso
(`[*.ps1] charset = utf-8-bom`) e há um teste que reprova nas duas direções:
script PowerShell sem BOM, e BOM em qualquer arquivo que não seja `.ps1`.

O motivo não é estético. O Windows PowerShell 5.1 lê `.ps1` sem BOM na página de
código ANSI: um `Ó` ou um travessão dentro de uma string se parte em dois
caracteres, e o byte que sobra é delimitador de string para o interpretador. O
resultado é um erro de parse relatado dezenas de linhas depois, em código sem
defeito. Ver [ADR 0008](./docs/adr/0008-codificacao-de-arquivo.md).

### Se você criar um arquivo de texto

Declare o fim de linha dele no [`.gitattributes`](./.gitattributes), junto do
bloco correspondente. A regra geral é **LF**; `.ps1`, `.psm1`, `.bat` e `.cmd` são
CRLF. Não confie no `* text=auto` que já está lá: ele normaliza dentro do Git,
mas na cópia de trabalho quem decide é o `core.autocrlf` da máquina de quem
clonou — `true` por padrão no Git para Windows. Um arquivo sem `eol` declarado,
portanto, chega com bytes diferentes conforme quem clona, e o portão 3, que
atesta bytes, reprova para essa pessoa sem que ninguém tenha editado conteúdo.
`test_todo_arquivo_de_texto_tem_fim_de_linha_declarado` reprova o esquecimento.

### Se o portão 3 reprovar

Reprovação do portão 3 significa que um artefato difere do manifesto versionado.
**O reflexo correto não é regenerar o manifesto.** É ler a lista de `ALTERADO`,
`ADICIONADO` e `REMOVIDO` e confirmar que cada linha corresponde a uma alteração
pretendida na sua contribuição.

```bash
python scripts/gerar_manifesto.py --verificar          # mostra a diferença
```

Se a diferença corresponde ao que você fez, regere e versione o novo hash raiz
**no mesmo commit**:

```bash
python scripts/gerar_manifesto.py
git diff manifest/          # revise antes de commitar
```

Se você não consegue explicar cada linha, o portão está certo. Investigue.

---

## Convenções de commit

[Conventional Commits](https://www.conventionalcommits.org/pt-br/), em português,
com escopo quando fizer sentido.

```
<tipo>(<escopo>): <descrição no imperativo, minúscula, sem ponto final>
```

| Tipo | Uso |
|---|---|
| `feat` | Novo comportamento |
| `fix` | Correção de defeito |
| `docs` | Apenas documentação |
| `test` | Apenas testes |
| `refactor` | Mudança que não altera comportamento |
| `chore` | Manutenção: dependências, configuração, CI |
| `conteudo` | Alteração de material editorial (ver abaixo) |

Escopos usados neste repositório: `agenda`, `artes`, `site`, `guardrails`, `pii`,
`manifesto`, `publicacao`, `ciclo`, `ci`, `docs`, `roadmap`.

### Exemplos

```
feat(ciclo): extrai o cálculo do dia do ciclo para scripts/ciclo.py
fix(guardrails): detecta "resultado garantido" e "em 30 dias"
test(guardrails): cobre negação por conjugação verbal
docs(governanca): registra a divergência de grafia do telefone
chore(deps): amplia a faixa do Pillow para <13
conteudo(agenda): atualiza hashtags de localidade (D-10)
```

### Commits de artefato

Alterações que regeram artefatos devem **declarar o novo hash raiz na mensagem**.
Isso torna o histórico do Git auditável sem precisar abrir o manifesto:

```
chore(manifesto): regera após atualização da agenda

hash raiz: <hash-raiz>
arquivos: 165
```

---

## Fluxo de pull request

```
1. Abra uma issue          descreva o problema ou a proposta antes do código
2. Crie um branch          feat/xxx, fix/xxx, docs/xxx
3. Implemente              com teste que cubra a mudança
4. Rode `make tudo`        tem que passar localmente
5. Abra o PR               o template pede o essencial
6. Aguarde a CI            lint → testes → portão 1 → portão 2 → portão 3
7. Aguarde revisão         CODEOWNERS exige aprovação em caminhos sensíveis
```

### O que a revisão vai olhar

| Critério | Peso |
|---|---|
| A mudança quebra alguma garantia declarada? | **Bloqueante** |
| Adiciona um teste que falha se a mudança for revertida? | Alto |
| Altera `manifest/` ou `manifest/inventario-pii.json`? | Requer justificativa explícita |
| Está consistente com os ADRs? Se não, há um ADR novo? | Alto |
| A documentação relacionada foi atualizada? | Médio |
| Os comentários explicam o **porquê** e não o **o quê**? | Médio |

### Caminhos que exigem aprovação de CODEOWNERS

- `quality/**` — a política de guardrails e de PII
- `manifest/**` — os registros de decisão
- `docs/governanca-de-dados.md` — a política de dados pessoais
- `LICENSE*`, `CITATION.cff` — licenciamento e atribuição
- `.github/workflows/**` — a CI, que é o que impõe os portões

Alterar um arquivo desses não é proibido. É deliberadamente mais difícil, porque
alterá-los muda o que o projeto afirma sobre si mesmo.

---

## Receitas: tarefas comuns

### Adicionar um dia ao ciclo

`CICLO` é uma constante em [`gerar_agenda.py`](./gerar_agenda.py). Alterá-la tem
efeito em cadeia:

```bash
# 1. Altere CICLO em gerar_agenda.py e adicione o conteúdo do dia novo
# 2. Regere tudo, na ordem correta
python gerar_agenda.py
python gerar_imagens.py
python preparar_site.py

# 3. Ajuste os testes de fronteira em tests/test_ciclo.py
python -m pytest tests/test_ciclo.py -q

# 4. Rode os portões e regere o manifesto
make verificar
python scripts/gerar_manifesto.py
```

Não esqueça: `test_hashtags_alternam_em_tres_blocos` depende do ciclo ter
múltiplo de 3.

### Adicionar uma salvaguarda editorial

1. Adicione um bloco `[[proibidos]]` em `quality/guardrails.toml` com `id`,
   `regex`, `severidade` e `motivo`.
2. **Adicione uma violação sintética** em `VIOLACOES_SINTETICAS` de
   [`tests/test_guardrails.py`](./tests/test_guardrails.py) que **deve** ser
   detectada.
3. **Adicione uma negação legítima** em `NEGACOES_LEGITIMAS` que **não pode** ser
   bloqueada.
4. Atualize a tabela em [`docs/portoes-de-qualidade.md`](./docs/portoes-de-qualidade.md).

Os passos 2 e 3 não são opcionais. Sem o 2, o portão é decorativo. Sem o 3, ele
será desligado por falso positivo.

### Adicionar uma categoria de dado pessoal

Exige alteração coordenada em **quatro** lugares:

1. `quality/pii.toml` — o padrão, com `categoria` e `motivo`
2. `docs/governanca-de-dados.md` — a política em linguagem humana
3. `manifest/inventario-pii.json` — `python scripts/verificar_pii.py --atualizar`
4. `tests/test_governanca_de_dados.py` — a expectativa, se a categoria for nova

A fricção é o controle. Se você está tentando evitar o passo 4, a categoria é
provavelmente um dado que não deveria estar no material.

### Alterar o telefone ou o handle

Definido em três lugares: `WA` em `gerar_agenda.py`, `PHONE` em
`gerar_imagens.py` e o metadado de `site/index.html`. Ver
[D-03](./docs/roadmap.md) — a consolidação em um lugar só é dívida aberta.

Depois de alterar, a linha de base de PII **precisa** ser regenerada, e
`FORMAS_DE_TELEFONE_CONHECIDAS` em
[`tests/test_governanca_de_dados.py`](./tests/test_governanca_de_dados.py)
atualizada.

### Corrigir um erro de digitação na agenda

**Não edite `Agenda-Diaria.md` à mão.** É um artefato derivado: sua alteração será
apagada na próxima execução de `gerar_agenda.py`, e o portão 3 vai reprovar antes
disso. Encontre a origem em `gerar_agenda.py` e corrija lá.

### Aceitar uma atualização de dependência (PR do Dependabot)

Todo PR do Dependabot chega com o portão 3 **vermelho**, e isso é esperado: o bot
altera `requirements-dev.txt` ou `.github/workflows/ci.yml`, que são artefatos
atestados, e ele não tem como regerar o manifesto. O vermelho não diz que a
atualização é ruim — diz que o artefato aprovado deixou de ser o artefato
publicado, e que alguém precisa explicar a diferença.

```bash
gh pr checkout <numero>                         # entre no branch do bot
python -m pip install -r requirements-dev.txt
python -m pytest -q                             # a versão nova quebra algo?
python scripts/gerar_manifesto.py               # regere e versione no mesmo commit
git commit -am "chore(manifesto): regera apos atualizacao de dependencia"
git push
```

O passo de regerar não é o mesmo que "fazer a CI passar": ele só é honesto depois
que a suíte rodou com a dependência nova. Para o `Pillow`, que decide os bytes das
artes, o PR traz diferenças de imagem — revise-as antes de regerar. É por isso que
as atualizações de imagem ficam agrupadas e separadas das ferramentas de
verificação em [`.github/dependabot.yml`](./.github/dependabot.yml).

---

## O que não aceitamos

Recusas documentadas, com o motivo. Não é rigidez — é evitar que a mesma proposta
seja discutida três vezes.

| Proposta | Motivo |
|---|---|
| Remover o nome ou o telefone do repositório | É material de divulgação. Removê-los torna o material inútil |
| Mover os geradores para `src/` | Quebraria o fluxo da titular ([ADR 0001](./docs/adr/0001-geradores-na-raiz.md)) |
| Regerar o manifesto para fazer a CI passar | Apaga a evidência de uma divergência real |
| Adicionar exceção de guardrail sem justificativa escrita | Uma exceção sem justificativa é um portão desligado |
| Aceitar falso positivo em guardrail | Um portão que grita errado é desligado em uma semana |
| Reescrever o histórico do Git | Destruiria a auditabilidade, que é a razão de existir do projeto |
| Migrar para CMS, banco de dados ou framework | Arquivos estáticos são auditáveis; um CMS não é |
| Adicionar dependência pesada | A superfície é mantida pequena para que o pipeline continue instalável |
| Publicar dados de cliente, sessão ou paciente | Proibido por princípio, não por preferência |
| Prometer resultado, cura ou prazo como recurso de marketing | Usa a vulnerabilidade de uma pessoa como argumento de venda |

Se você discorda de um destes itens, abra uma issue. Decisões estruturais são
revistas por ADR — este repositório documenta **por que** decidiu, justamente para
que a decisão possa ser contestada com argumento.

---

## Código de conduta

Este projeto segue o [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md). O contexto do
material — mães atípicas, pessoas em situação de vulnerabilidade — é razão
adicional para rigor no tratamento de quem participa.

---

## Dúvidas

Abra uma issue com a etiqueta `pergunta`. Nenhuma pergunta sobre por que uma
salvaguarda existe é considerada óbvia, e a resposta provavelmente já está em
[`docs/`](./docs) ou em um [ADR](./docs/adr/).
