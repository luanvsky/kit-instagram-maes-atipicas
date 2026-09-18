# Roadmap e dívidas técnicas

> **O que este documento é.** O registro honesto do que este projeto **não** faz
> bem hoje. Uma dívida técnica não declarada é uma dívida que ninguém paga; uma
> dívida declarada com critério de aceitação é trabalho agendado.

---

## 1. Como as dívidas são classificadas

| Severidade | Critério |
|---|---|
| 🔴 **Alta** | Compromete uma garantia que o projeto afirma ter, ou bloqueia uma decisão de negócio |
| 🟠 **Média** | Reduz confiabilidade ou aumenta custo de manutenção sem quebrar garantia |
| 🟡 **Baixa** | Atrito de uso, documentação ou ergonomia |

Cada item tem **critério de aceitação**: a condição objetiva que o fecha. Um item
sem critério objetivo é uma intenção, não uma tarefa.

---

## 2. Dívidas abertas

### D-01 · 🔴 A página pública não é gerada por script

**Situação.** `site/index.html` é a única página pública do serviço — a que
aparece no Google, a que converte visitante em contato. É o ativo de maior valor
de negócio do projeto. E **não é produzida por nenhum script**: `preparar_site.py`
apenas a valida (linha ~306).

**Consequência.** A página mais importante está fora do pipeline determinístico.
Seu conteúdo não é rastreável até uma fonte declarativa, não aparece em
`Agenda-Diaria.md`, e uma alteração nela não é reproduzível. Ela é,
simultaneamente, fonte e artefato.

**Critério de aceitação.** O texto de `site/index.html` passa a ser gerado a
partir de um bloco declarativo em `gerar_agenda.py` (ou de um `conteudo-site.md`
próprio), e `preparar_site.py --verificar` reprova se a página publicada divergir
do que o gerador produz.

**Verificação associada.** `tests/test_artefatos.py::test_pagina_publica_e_indexavel`
já cobre a propriedade de indexação; falta a cobertura de conteúdo.

---

### D-02 · ✅ Resolvido em 2026-09-18 · O titular do copyright do código era um marcador

**Situação (histórica).** [`LICENSE-CODE`](../LICENSE-CODE) continha o marcador de
titular em vez de um nome real; o campo `author` de
[`CITATION.cff`](../CITATION.cff) estava no mesmo estado.

**Consequência.** Um arquivo de licença com marcador não é licença válida. A
atribuição de autoria do código ficaria indefinida e a citação acadêmica,
incompleta — o que é relevante para a linha de pesquisa declarada em
[`contexto-de-pesquisa.md`](contexto-de-pesquisa.md).

**Resolução.** O titular do copyright é **Victor de Melo**, mantenedor e
responsável técnico do repositório: [`LICENSE-CODE`](../LICENSE-CODE) traz
`Copyright (c) 2026 Victor de Melo` e [`CITATION.cff`](../CITATION.cff) o declara
como autor, com o alias `luanvsky` e o endereço de encaminhamento do GitHub em
`contact`. A substituição é feita por
[`scripts/publicar-no-github.ps1`](../scripts/publicar-no-github.ps1) a partir do
parâmetro `-Titular`, de modo que a próxima publicação já nasce com o nome
preenchido. O commit da publicação inicial (`3e50860`) é a atribuição fundadora —
o `git tag -s` fica para D-14.

**Bloqueio anterior.** Dependia de decisão da titular: se o código é atribuído a
ela, a um colaborador técnico, ou a ambos.

**Verificação.** `tests/test_metadados.py` reprova se o marcador de titular
sobreviver em qualquer arquivo do repositório publicado.

---

### D-03 · 🟠 Duas grafias para o mesmo telefone

**Situação.** O número aparece como `(79) 9 9816-9562` no corpo do conteúdo e
como `79 9816-9562` no metadado schema.org `"telephone"` de `site/index.html`,
grafado `+55 79 9816-9562`. A forma do metadado **não tem o nono dígito** do
celular.

**Consequência.** Metadado é lido por máquina. Motores de busca e assistentes
podem exibir a forma incompleta, que não completa a chamada a partir de outro
DDD ou do exterior.

**Critério de aceitação.** Uma única forma canônica, usada em `gerar_agenda.py`,
`gerar_imagens.py`, `preparar_site.py` e `site/index.html`, definida em um só
lugar do código. A linha de base de PII regenerada, e
`FORMAS_DE_TELEFONE_CONHECIDAS` em
[`tests/test_governanca_de_dados.py`](../tests/test_governanca_de_dados.py)
reduzida a um elemento.

**Bloqueio.** Alterar o número exibido publicamente é decisão da titular, não da
engenharia.

**Estado.** O teste `test_telefone_inventariado_e_o_oficial` **já garante** que
não surja um número *diferente*. A divergência de grafia é a dívida.

---

### D-04 · 🟠 A fórmula do ciclo existe em duas linguagens

**Situação.** `gerar_agenda.py` escreve JavaScript que calcula o dia de hoje no
navegador (bloco `diaDeHoje`, ~linha 535). `scripts/ciclo.py` faz a mesma conta
em Python. São duas implementações da mesma regra.

**Consequência.** Se a fórmula mudar — `CICLO` de 21 para 28, por exemplo — os
dois precisam mudar juntos. O esquecimento produz divergência silenciosa: a
página mostra um dia e o CLI entrega outro.

**Mitigação existente.** `tests/test_ciclo.py` cobre dez casos de fronteira em
Python, e `test_coerencia_com_a_agenda_gerada` confirma que o pacote do CLI
corresponde ao conteúdo da agenda. O lado JavaScript **não** tem teste.

**Critério de aceitação.** O gerador emite o bloco JavaScript **a partir de** um
template que recebe `INICIO` e `CICLO` já resolvidos, de modo que a constante
exista uma vez só. Alternativa aceitável: teste end-to-end com navegador
headless, cobrindo as mesmas fronteiras que `test_dia_do_ciclo`.

---

### D-05 · 🟠 `docs/` está fora do escopo da varredura de conteúdo

**Situação.** `[varredura].escopo` em
[`quality/guardrails.toml`](../quality/guardrails.toml) cobre 9 arquivos de
conteúdo. `docs/`, `scripts/` e `tests/` ficam de fora porque **precisam** citar
os termos proibidos para documentá-los e testá-los.

**Consequência.** Um termo proibido escrito em uma seção nova de `docs/` não é
detectado. A brecha é inevitável — documentar a regra exige nomeá-la — mas hoje
não tem controle compensatório nenhum.

**Critério de aceitação.** Uma regra adicional que varra `docs/` com um modo
"citação permitida": o termo só é aceito entre crases, em bloco de código ou em
linha que declare a regra. Ou, mais simples: um teste que verifique que os
termos invioláveis aparecem em `docs/` **apenas** em contexto declarado.

---

### D-06 · 🟠 Git dentro de pasta sincronizada pelo OneDrive

**Situação.** O repositório vive em
`C:\Users\victo.000\OneDrive\Área de Trabalho\Instagram-Maes-Atipicas`.

**Consequência.** O OneDrive sincroniza o diretório `.git`, que é sensível a
escritas concorrentes e a arquivos bloqueados. Já foi observado ruído de
sincronização na forma de arquivos ` (conflito)` e `~$`, tratados como exclusão
explícita em `gerar_manifesto.py`. O risco de corrupção de índice não é
desprezível.

**Critério de aceitação.** O repositório movido para fora da árvore do OneDrive,
com a pasta de trabalho mantida na árvore por conveniência da titular. Ou
`core.fsmonitor` desabilitado e `git gc` periódico, com o risco documentado
como aceito.

---

### D-07 · 🟡 `site/trabalho.html` também não é gerado

**Situação.** Mesmo caso de D-01, mas de menor impacto: a página é uma área de
trabalho com `noindex`, não a vitrine pública.

**Critério de aceitação.** Incluída no mesmo gerador que resolver D-01.

---

### D-08 · 🟡 Sem verificação de hash no caminho de publicação

**Situação.** O manifesto atesta integridade no Git, mas `preparar_site.py` não
confere o manifesto antes de copiar para `site/`. Se alguém editar
`Agenda-Diaria.md` à mão e rodar `preparar_site.py` sem rodar os portões, a
divergência chega à publicação.

**Consequência.** Os portões protegem a CI, não o caminho manual de publicação.
Como o caminho manual é o que a titular usa, a lacuna é relevante.

**Critério de aceitação.** `preparar_site.py` executa a verificação do manifesto
antes de copiar, ou um `pre-publicar` documentado que a titular execute — com
uma mensagem de erro que explique em português o que fazer.

---

### D-09 · 🟡 `pyproject.toml` sem metadados de contribuição

**Situação.** O bloco `[project]` declara `authors` sem `email` e sem `urls` de
repositório (os `urls` apontam para o site publicado, não para o GitHub).

**Critério de aceitação.** Após a publicação, `Homepage` aponta para o
repositório, `Repository` e `Issues` são declarados.

---

### D-10 · 🟡 Placeholder de cidade nas hashtags

**Situação.** O bloco de hashtags usa `#sergipe` e `#aracaju` (ver
`HASHTAGS` em `gerar_agenda.py`, linhas 15-25).

**Consequência.** Se a atuação não for em Sergipe, o alcance local é perdido —
e hashtag de localidade errada é pior que hashtag genérica, porque não converte.

**Critério de aceitação.** Decisão registrada da titular sobre a cidade de
atuação; `HASHTAGS` atualizado; agenda regenerada; manifesto regerado.

---

### D-11 · 🟡 Valor da sessão não publicado

**Situação.** A seção 10-B do kit trata do valor da sessão, e ele não está
definido nem divulgado no material nem em `site/index.html`.

**Consequência.** A ausência de preço é, na prática, uma barreira de contato:
quem procura precisa perguntar. É decisão de negócio da titular, não de
engenharia.

**Critério de aceitação.** Valor definido e publicado na página pública, com
`priceRange` no metadado schema.org `"Service"` de `site/index.html`.

**Nota de engenharia.** Quando isso for feito, atualizar `site/index.html`
significa editar um arquivo **não gerado** — o que é exatamente o problema D-01.
Vale resolver D-01 antes desta.

---

### D-12 · 🟡 Sem linter de Markdown ou de links

**Situação.** `ruff` cobre Python. Os documentos de `docs/`, os arquivos de
governança na raiz e os ADRs não passam por verificação de estilo nem por
checagem de links quebrados.

**Consequência.** Um link relativo quebrado em `docs/` só é descoberto por leitura
humana. Com 7 ADRs e 7 documentos em `docs/`, a chance de um link quebrar em uma
reorganização é real.

**Critério de aceitação.** `markdownlint` e `lychee` (ou equivalente) integrados
ao alvo `make lint` e à CI, com os documentos de `docs/` passando.

---

### D-13 · 🟠 `.github/` está fora do escopo da varredura de PII

**Situação.** `ignorar_diretorios` em [`quality/pii.toml`](../quality/pii.toml)
inclui `.github`. A exclusão foi decidida quando o diretório ainda não existia;
depois passaram a viver ali um workflow e quatro modelos de issue.

**Consequência.** O portão 2 é o único controle automatizado de dado pessoal
neste repositório, e ele não olha para o diretório onde texto livre de terceiros
tende a entrar. Um modelo de issue é, por definição, um lugar onde alguém cola
nome, telefone e relato.

**Critério de aceitação.** `.github/` reentra no escopo, com as exceções
necessárias declaradas **nominalmente** — como foi feito para `scripts/`, com a
regra de ruído `endereco_de_exemplo` — em vez de um diretório inteiro ignorado.

**Por que não foi feito agora.** Ao medir, as únicas ocorrências no diretório são
o endereço privado de commit do GitHub, o endereço de exemplo em instrução e o
trailer de coautoria: todas já cobertas por `endereco_de_exemplo`. O bloqueio não
é técnico, é de prioridade — a mudança exige que o inventário de PII seja
regenerado e revisado à mão, o que é uma decisão consciente e não um ajuste de
configuração.

---

### D-14 · 🟡 O hash raiz não tem atestação fora do próprio manifesto

**Situação.** Por causa do ponto fixo descrito em
[`reprodutibilidade.md`](reprodutibilidade.md), o hash raiz e o total de bytes do
conjunto vivem apenas em `manifest/artefatos.json`, que é o único diretório
excluído da própria cobertura. Os outros dois lugares onde o valor aparece — a
mensagem do commit e a anotação da tag — não são verificados por portão nenhum.

**Consequência.** Quem clona o repositório consegue conferir cada arquivo pelo
manifesto, mas a conferência do **conjunto** depende de acreditar no
`artefatos.json` que veio no clone. Não há assinatura criptográfica ligando o hash
raiz a um momento no tempo.

**Critério de aceitação.** A primeira tag anotada do projeto carrega o hash raiz
na mensagem, e o procedimento de publicação passa a exigir `git tag -a` com esse
valor. Assinatura GPG da tag é o degrau seguinte, quando existir chave
configurada.

---

### D-15 · 🟡 Testes de governança pulam em silêncio sem `.git`

**Situação.** Dois testes em
[`tests/test_governanca_de_dados.py`](../tests/test_governanca_de_dados.py)
dependem de um repositório Git inicializado e são marcados como `skip` quando
`.git` não existe — o que é o caso da árvore de trabalho antes da primeira
publicação.

**Consequência.** `pytest` termina com sucesso relatando testes pulados. Em um
clone real `.git` sempre existe, então a cobertura efetiva em CI não é reduzida;
o risco é local, e o efeito é dar a impressão de cobertura maior do que a
executada.

**Critério de aceitação.** Um modo de execução que trate `skip` inesperado como
falha — ou a marcação explícita de cada skip com o motivo e o responsável por
resolvê-lo.

**Medição feita (2026-09-18).** A dúvida que importava era se os dois testes
passariam ou falhariam quando `.git` existisse — uma falha latente só apareceria
no primeiro `git init` de quem clonasse. A árvore foi copiada para um diretório
temporário, inicializada com `git init -b main`, commitada e executada:

| Cenário | Resultado |
|---|---|
| Sem `.git` (árvore de trabalho) | 132 passed, **2 skipped** com motivo declarado |
| Com `.git` (cópia temporária) | **134 passed, 0 skipped** |

Ou seja: não havia falha escondida atrás do `skip`, e o manifesto continua
conferindo byte a byte em uma árvore que contém `.git`. A dívida permanece aberta
apenas quanto à **forma** — o skip não reprova nada hoje.

---

## 3. Riscos — distintos de dívidas

Dívida é algo que se sabe estar faltando. Risco é algo que pode acontecer. Os
riscos abaixo não têm correção agendada, porque dependem de evento externo:

| Risco | Probabilidade | Impacto | Mitigação declarada |
|---|---|---|---|
| Material da titular ser copiado comercialmente | Média | Alto | Licença CC BY-NC-ND no conteúdo ([ADR 0006](adr/0006-licenca-dupla.md)) — dissuasão, não impedimento técnico |
| Dado de cliente entrar no material publicado | Média | **Alto** | `nome_de_terceiro` é crítico, **case-sensitive**; revisão humana |
| Dado pessoal em imagem não detectado pela varredura | Média | Alto | Verificação de EXIF (zero em 46); limite declarado |
| Corrupção do índice Git pelo OneDrive | Baixa | Alto | D-06 |
| Vazamento de `projectId`/`orgId` da Vercel | Muito baixa | Baixo | `.vercel/` ignorado, com teste em dois níveis |
| Um contribuidor regerar o manifesto para "consertar" a CI | Média | **Alto** | Procedimento documentado em [`portoes-de-qualidade.md`](portoes-de-qualidade.md); `CODEOWNERS` exige revisão de `manifest/` |
| Terceiro publicar versão modificada do conteúdo com o nome da titular | Baixa | Alto | ND na licença; identidade visual marcada |

O risco que mais preocupa este projeto é o penúltimo. A CI reprovar por
divergência de manifesto é o comportamento **correto**, e existe uma tentação
natural de "consertar" regenerando. A mitigação é processual, não técnica — por
isso o procedimento está escrito em dois lugares e `manifest/` exige aprovação
explícita.

---

## 4. Dívidas decididamente **não** resolvidas

Riscos de escopo: coisas que se poderia fazer e que se decidiu não fazer. Ficam
registradas para que a decisão seja visível.

| Não fazemos | Por quê |
|---|---|
| Mover os geradores para `src/` | Quebraria o fluxo da titular ([ADR 0001](adr/0001-geradores-na-raiz.md)) |
| Publicar o pacote no PyPI | Ferramenta de uso estritamente local |
| Eliminar o nome e o telefone do repositório | Tornaria o material inútil — é material de divulgação |
| Cifrar campos de dado pessoal | Não há dado que justifique; o controle é repositório privado |
| Controle de acesso por linha de dado | Complexidade desproporcional ao volume |
| Reescrever o histórico do Git para remover dado | Destruiria a auditabilidade, que é a razão de existir do projeto |
| Migrar para um CMS ou banco de dados | Arquivos estáticos são auditáveis; um CMS não é |
| Adotar W3C PROV formalmente | Formalismo desproporcional; a seção 4 de [`contexto-de-pesquisa.md`](contexto-de-pesquisa.md) propõe isso como **trabalho de pesquisa**, não como requisito deste projeto |

---

## 5. Ordem de trabalho sugerida

A ordem não é por severidade isolada, mas por **dependência**:

```
# D-02 (nome do titular nas licenças) saiu desta cadeia em 2026-09-18
D-01  página pública no pipeline
  │   desbloqueia D-11 (valor da sessão precisa editar index.html)
  ▼
D-11  valor da sessão publicado
  │
  ├──► D-03  telefone canônico
  ├──► D-10  hashtags da cidade certa
  └──► D-09  metadados do repositório
         │
         ▼
D-08  verificação de integridade no caminho de publicação
D-05  varredura de docs/
D-13  `.github/` dentro do escopo de PII
D-04  fórmula do ciclo em um só lugar
D-06  migração para fora do OneDrive
D-12  linter de Markdown e de links
D-14  atestação do hash raiz na primeira tag anotada
D-15  skips silenciosos nos testes de governança
```

Os itens de D-03 a D-15 são independentes entre si e podem ser feitos em
qualquer ordem depois de D-01.

---

## 6. Changelog do roadmap

| Data | Alteração |
|---|---|
| 2026-09-18 | Documento criado. Dívidas D-01 a D-12 levantadas na auditoria de registro do repositório |
| 2026-09-18 | D-13 a D-15 acrescentadas após a construção do portão 0: escopo de PII em `.github/`, atestação do hash raiz e skips silenciosos |
| 2026-09-18 | D-15 medida em cópia temporária com `git init`: com `.git`, 134 testes passam e nenhum é pulado. O defeito de declaração de fim de linha em `site/.vercelignore` foi encontrado nessa mesma execução |
| 2026-09-18 | D-02 resolvida na publicação inicial: `LICENSE-CODE` e `CITATION.cff` passam a nomear **Victor de Melo** como titular. A publicação real também expôs dois defeitos na etapa de substituição de marcadores, agora cobertos por teste — ver `docs/adr/0008` e a entrada de correção no [`CHANGELOG.md`](../CHANGELOG.md) |

---

## Leitura relacionada

- [`catalogo-de-artefatos.md`](catalogo-de-artefatos.md) — onde D-01 e D-07 se materializam
- [`portoes-de-qualidade.md`](portoes-de-qualidade.md) — onde D-05 e D-08 se materializam
- [`governanca-de-dados.md`](governanca-de-dados.md) — onde D-03 se materializa
- [`contexto-de-pesquisa.md`](contexto-de-pesquisa.md) — como as dívidas viram agenda de pesquisa
- [`reprodutibilidade.md`](reprodutibilidade.md) — onde D-14 se materializa (o ponto fixo do hash raiz)
- [`CHANGELOG.md`](../CHANGELOG.md) — o que já mudou
