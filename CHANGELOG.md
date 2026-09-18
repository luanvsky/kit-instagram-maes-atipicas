# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/), e o
versionamento segue [Semantic Versioning](https://semver.org/lang/pt-BR/).

## Como as versões são numeradas aqui

Este projeto não publica biblioteca. O número de versão descreve o **material
editorial e a infraestrutura que o produz**, tratados como um artefato único.
Os critérios são adaptados:

| Componente | Muda quando | Exemplo |
|---|---|---|
| **MAJOR** | O conteúdo ou o contrato muda de forma incompatível: novo ciclo, alteração do escopo do serviço, mudança de licença, mudança de regra editorial | O ciclo deixa de ser 21 dias |
| **MINOR** | Adição compatível: nova salvaguarda, novo portão, novo documento de governança, nova categoria de artefato | Portão 3 passa a verificar assinatura |
| **PATCH** | Correção compatível: defeito em gerador, falso positivo de guardrail, correção de redação na documentação | `promessa_de_resultado` deixa de pegar "resultado garantido" |

O **hash raiz** do manifesto é o identificador de conteúdo da versão. Duas
releases com o mesmo hash raiz são o mesmo material. Ver
[`docs/reprodutibilidade.md`](./docs/reprodutibilidade.md).

A versão corrente vive em [`pyproject.toml`](./pyproject.toml) e em
[`CITATION.cff`](./CITATION.cff). As três declarações precisam concordar.

---

## Convenções das entradas

Cada entrada é rastreável até uma decisão. As etiquetas usadas:

| Etiqueta | Significado |
|---|---|
| **D-nn** | Dívida registrada em [`docs/roadmap.md`](./docs/roadmap.md) |
| **ADR-nnnn** | Decisão registrada em [`docs/adr/`](./docs/adr/) |
| **R-n** | Regra editorial inviolável (ver [seção 6](#6-as-regras-editoriais-invioláveis)) |

Toda entrada que regera artefatos declara a nova **contagem de arquivos
atestados** — a única medida global que pode viver dentro de um arquivo
atestado. O **hash raiz** e o total de bytes ficam em
[`manifest/artefatos.json`](./manifest/artefatos.json), na mensagem do commit e
na anotação da tag, e **nunca aqui**: esta página faz parte do conjunto que o
hash atesta, então citá-lo seria uma autorreferência sem solução. Ver o ponto
fixo em [`docs/reprodutibilidade.md`](./docs/reprodutibilidade.md).

---

## [Não publicado]

### Adicionado

- `CONTRIBUTING.md` — convenções de commit, fluxo de pull request e receitas para
  as tarefas comuns (adicionar dia ao ciclo, adicionar salvaguarda, adicionar
  categoria de PII, corrigir erro de digitação na agenda).
- `SECURITY.md` — canais privados de relato, definição ampliada de incidente de
  dado pessoal, controles implementados e limites declarados do que não é coberto.
- `GOVERNANCE.md` — os dois eixos de autoridade (autoral e técnica), caminhos
  protegidos, e o conflito declarado entre transparência e proteção de dados.
- `CODE_OF_CONDUCT.md` — código próprio, adaptado dos princípios do Contributor
  Covenant, com 15 itens de comportamento inaceitável específicos ao contexto.
- `CITATION.cff` — metadados de citação, com os 4 eixos de contribuição
  intelectual declarados.
- `.github/workflows/ci.yml` — matriz Python 3.11/3.12/3.13, seis jobs, incluindo
  a conferência do manifesto com `sha256sum -c`, ferramenta de terceiro.
- `.github/CODEOWNERS` — proteção dos caminhos que impõem as garantias.
- `.github/dependabot.yml` — atualização semanal de dependências.
- `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/` — template de PR
  com as três confirmações obrigatórias e formulários de issue.
- `scripts/verificar-tudo.ps1` — os quatro portões, a análise estática (com a
  conferência de formatação) e a suíte, em etapas numeradas, para Windows.
- `scripts/publicar-no-github.ps1` — publicação assistida do repositório.
- `scripts/normalizar_eol.py` — **portão 0**: verifica a forma canônica de fim de
  linha e, com `--aplicar`, corrige. Só converte `\r\n`; um `\r` isolado é
  deixado como está, para não esconder sinal de corrupção.
- [`docs/adr/0007-fim-de-linha-canonico.md`](./docs/adr/0007-fim-de-linha-canonico.md)
  — a decisão do portão 0, com as quatro alternativas descartadas.
- [`docs/adr/0008-codificacao-de-arquivo.md`](./docs/adr/0008-codificacao-de-arquivo.md)
  — a codificação de arquivo como decisão explícita: UTF-8 sem BOM em todo o
  texto, com exceção de `.ps1`, onde o BOM é o que faz o Windows PowerShell 5.1
  honrar o que está escrito.
- `tests/test_metadados.py` — 20 testes de coerência entre o que a documentação
  **declara** e o que os scripts, o `Makefile` e a CI **fazem**. Cobre a
  propriedade que o projeto mais arriscava perder: os quatro portões existirem nos
  três caminhos de execução.
- `tests/` — 5 módulos de teste e 1 `conftest.py` com 9 fixtures compartilhadas,
  135 testes coletados.
- `.gitattributes` — normalização de fim de linha, classificação binária de PNG
  (evita que o Git tente fazer diff ou conversão de texto) e marcação de artefato
  gerado.

### Alterado

- `gerar_agenda.py`: `pacote()` passou a incluir a linha `*Formato:*` no bloco do
  WhatsApp. `Agenda-Diaria.md` permanece **byte-idêntico** ao original;
  `Agenda-Diaria.html` mudou apenas nas 21 linhas de texto do pacote.
- `README.md`, `docs/arquitetura.md`, `docs/reprodutibilidade.md` e
  `docs/portoes-de-qualidade.md`: nomes de teste citados foram corrigidos para os
  nomes reais (`test_gerador_de_agenda_e_deterministico`,
  `test_pngs_sao_rgb_e_sem_metadados_de_camera`,
  `test_kit_publicado_e_igual_a_fonte`). Documentação que cita teste inexistente é
  pior que documentação ausente.
- **Fim de linha canônico em todo o texto versionado (ADR 0007).** Os 62 arquivos
  de texto estavam em CRLF no disco enquanto `.gitattributes` declarava LF como
  forma canônica. O manifesto atesta bytes e é conferido por `sha256sum -c`, que
  não normaliza nada: a divergência faria a CI reprovar no `ubuntu-latest` sem que
  nenhum conteúdo tivesse mudado. A regra passou a ser LF no disco, exceto
  `.ps1`, `.psm1`, `.bat` e `.cmd`.
- **Portão 0 — forma canônica de fim de linha.** `scripts/normalizar_eol.py`
  verifica e, com `--aplicar`, corrige. Ele tem o número zero porque não julga
  conteúdo: é pré-condição dos portões 1 e 3, já que comparação de hash só tem
  sentido entre bytes iguais. O conjunto passou de três para **quatro portões**, e
  `make verificar` virou `eol conteudo pii manifesto`. O `Makefile` ganhou o alvo
  `eol`; `scripts/verificar-tudo.ps1` e a CI ganharam a mesma etapa.
- **Escopo do portão 1 ampliado de 7 para 9 arquivos.** Passaram a ser varridos
  [`site/index.html`](./site/index.html) — a página pública, o único arquivo que
  fala com quem não é a titular — e [`galeria.html`](./galeria.html). Sem isso, a
  salvaguarda mais visível do projeto era a única que ninguém verificava
  automaticamente. Política `quality/guardrails.toml` de `1.2.0` para `1.3.0`.
- `docs/catalogo-de-artefatos.md`: removidas as colunas "Linhas", "Bytes" e
  "Testes" das oito tabelas. Um número medido, escrito à mão em documentação,
  fica errado no commit seguinte. O tamanho de cada arquivo está em
  `manifest/artefatos.json`, que é gerado; a documentação descreve estrutura e
  responsabilidade, que são estáveis.
- `README.md`, `docs/arquitetura.md`, `docs/portoes-de-qualidade.md`,
  `docs/catalogo-de-artefatos.md`, `docs/reprodutibilidade.md` e
  `docs/roadmap.md`: contagens, números de seção e nomes de portão sincronizados
  com o estado real do repositório. As dívidas passaram de D-01…D-12 para
  D-01…D-15.
- **Análise estática executada pela primeira vez.** O `ruff` nunca havia rodado
  neste repositório: `ruff check` reprovava com 93 achados (59 `dict()` sem
  argumentos, 14 `from __future__ import annotations` desnecessários, 3 blocos de
  `import` fora de ordem, 10 nomes fora da convenção, 1 f-string sem
  interpolação) e `ruff format --check` reprovava 10 arquivos — e a CI escrita
  para o projeto exige **os dois**. Ou seja: a CI nasceria vermelha. Corrigido o
  código, não as regras. A regeneração dos três geradores depois da correção
  produziu **saída byte-idêntica**, o que prova que a limpeza não tocou em
  conteúdo.
- `scripts/verificar-tudo.ps1`: ganhou a etapa `ruff format --check` e a numeração
  das etapas passou a ser calculada a partir da lista, em vez de escrita à mão. A
  contagem fixa em "n/total" envelheceria na primeira etapa acrescentada — e a
  omissão da conferência de formatação no caminho local produzia a pior
  combinação possível: "passou aqui, quebrou na CI".
- `docs/reprodutibilidade.md`: declara o que foi **medido** (Python 3.14.7 no
  Windows, os quatro portões e a suíte) e o que é apenas **declarado** para a
  matriz da CI (3.11, 3.12, 3.13). A diferença importa: número de versão
  declarado em arquivo de configuração não é teste de compatibilidade.
- `docs/governanca-de-dados.md`: registra que 7 das 8 ocorrências da segunda
  forma do telefone estão na **documentação da própria divergência**. O portão 2
  não separa texto que descreve o dado de texto que o contém, e não deveria: um
  inventário que excluísse a documentação esconderia o registro que o torna
  auditável.
- **Contagem de artefatos atestados: 164 → 165**, pelo ADR 0008. A contagem é a
  única medida global que pode viver dentro de um arquivo atestado (o hash raiz
  não pode — ver o ponto fixo em [`docs/reprodutibilidade.md`](./docs/reprodutibilidade.md)),
  e ela foi atualizada em todos os arquivos que a citam. Nos ADRs e nas seções de
  release já fechadas a contagem permanece a da data: um registro de decisão
  descreve o estado em que a decisão foi tomada, não o estado de hoje.
- **D-02 resolvida (ver [ADR 0006](./docs/adr/0006-licenca-dupla.md)):** o titular
  do copyright do código agora tem nome. [`LICENSE-CODE`](./LICENSE-CODE) traz
  `Copyright (c) 2026 Victor de Melo`, e [`CITATION.cff`](./CITATION.cff) o declara
  como autor, com o alias `luanvsky` e o endereço de encaminhamento do GitHub em
  `contact`. As três listas de autores do `CITATION.cff` foram corrigidas: a
  entrada anterior estava invertida (`family-names: Victor de Melo` /
  `given-names: luanvsky`), o que tratava o handle como sobrenome e produzia uma
  citação com autor inexistente.
- `docs/roadmap.md`, `docs/adr/0006-licenca-dupla.md` e `README.md`: D-02 passa a
  constar como resolvida, com a situação histórica preservada; a cadeia de
  dependências da seção 5 do roadmap começa em D-01, e a tabela de dívidas do
  `README` lista D-01, D-03 e D-04 em vez de D-01, D-02 e D-03 (as dívidas são
  quinze, não doze).
- `docs/adr/0008-codificacao-de-arquivo.md`: registra o **incidente de
  2026-09-18** — a primeira publicação real apagou o BOM do próprio script de
  publicação — e as duas regras que saíram dele: quem reescreve um arquivo decide
  o BOM pelos bytes originais, e a varredura de marcadores não se inclui.
- [`CONTRIBUTING.md`](./CONTRIBUTING.md): receita **Aceitar uma atualização de
  dependência (PR do Dependabot)**. Todo PR do bot nasce com o portão 3 vermelho,
  porque ele altera artefato atestado e não regera o manifesto; sem isso escrito,
  o vermelho parece defeito do projeto em vez de consequência da atestação.

### Corrigido

- **`site/.vercelignore` era o único arquivo de texto atestado sem fim de linha
  declarado** no `.gitattributes`. Ele herdava `* text=auto`, que normaliza dentro
  do Git mas deixa a cópia de trabalho à mercê do `core.autocrlf` da máquina — e
  o padrão do Git para Windows é `true`. O arquivo está em LF hoje, e num clone no
  Windows chegaria em CRLF: o portão 3 confere byte a byte e a CI usa
  `sha256sum -c`, que não normaliza nada, então o repositório nasceria com a CI
  vermelha para quem clonasse no Windows, sem que ninguém tivesse editado
  conteúdo. O defeito só apareceu quando este repositório foi submetido a um
  `git init` de verdade — o Git avisou que trocaria LF por CRLF na próxima leitura
  do arquivo. Corrigida a declaração e criado o teste
  `test_todo_arquivo_de_texto_tem_fim_de_linha_declarado`, que lê o
  `.gitattributes` com a **mesma precedência do Git** (ganha a última regra que
  casa, não a mais específica), cruza com a lista de arquivos atestados e recusa
  as duas divergências possíveis: texto sem `eol` declarado e bytes no disco
  diferentes do declarado.
- **`scripts/publicar-no-github.ps1` não era executável pelo Windows PowerShell
  5.1** — a versão que vem instalada no Windows. `-Simular`, o modo que não altera
  nada e serve justamente para conferir antes de publicar, reprovava com quatro
  erros de parse, três deles apontando para linhas sem defeito (`>` e `Security:`
  dentro de strings). A causa não estava nas linhas: o arquivo é UTF-8 **sem
  BOM**, e o PowerShell 5.1 lê arquivo sem BOM na página de código ANSI — o `Ó` de
  `REPOSITÓRIO` e os travessões das mensagens se partem em dois caracteres, e o
  byte que sobra é delimitador de string para o tokenizador da linguagem. Uma
  string aberta por acidente deslocou o parse até 180 linhas adiante. Os dois
  `.ps1` passaram a ser gravados em UTF-8 **com** BOM, `.editorconfig` declara a
  exceção (`[*.ps1] charset = utf-8-bom`) e dois testes a fixam nos dois sentidos:
  `.ps1` sem BOM reprova, BOM fora de `.ps1` também — nos demais arquivos os três
  bytes são conteúdo, e deslocam a primeira linha de toda varredura de texto,
  inclusive das exceções ancoradas com `^` do portão 1. Ver
  [ADR 0008](./docs/adr/0008-codificacao-de-arquivo.md).
- `scripts/verificar-tudo.ps1`: as etapas eram numeradas a partir de `0` no
  rótulo e a partir de `1` no cabeçalho impresso pelo script de publicação, o que
  fazia "0/7 fim de linha" e "1/7 Portões de qualidade" aparecerem na mesma tela
  apontando para coisas diferentes. As sete etapas agora aparecem como `1/7` a
  `7/7`.
- `scripts/preparar_site.py`: três chamadas `Path.write_text()` sem
  `newline="\n"` gravavam CRLF no Windows (`trabalho.html`, `robots.txt`,
  `vercel.json`). A regeneração passou a produzir **zero diferenças** nos 53
  arquivos de `site/`.
- Falso positivo no portão 2: `scripts/publicar-no-github.ps1` era reprovado por
  `usuario@users.noreply.github.com`, `voce@exemplo.com` e pelo trailer de
  coautoria. A regra de ruído `endereco_de_exemplo` cobre o domínio reservado por
  RFC 2606 e os endereços `*.users.noreply.github.com`, e exige o **domínio
  final** — assim não mascara um endereço real escrito na mesma linha. O arquivo
  passou a declarar 5 entradas de ruído, cada uma com o motivo escrito.
- `docs/roadmap.md`: dívidas D-13 a D-15 levantadas — `.github/` fora do escopo do
  portão 2, ausência de atestação do hash raiz fora do próprio manifesto, e skips
  silenciosos nos testes de governança quando não há `.git`.
- `.github/workflows/ci.yml` declarava um passo
  `python gerar_imagens.py --apenas-galerias`, flag que não existe no gerador. Ou
  seja: a CI teria falhado na primeira execução, por um comando inventado.
- `tests/test_governanca_de_dados.py`: o subprocesso que executa o portão 2 usava
  `"python"` literal e não definia `PYTHONIOENCODING`. No Windows, o filho gravava
  a página de código local e o relatório acentuado voltava corrompido — o pior
  lugar possível para um erro de codificação, porque é justamente a saída que
  atesta a ausência de dado pessoal. Passou a usar `sys.executable` com
  `PYTHONIOENCODING=utf-8`.
- **A substituição de marcadores apagava o BOM e reescrevia a própria tabela.**
  `scripts/publicar-no-github.ps1` gravava todo arquivo com `UTF8Encoding($false)`
  e, como ele mesmo continha um marcador de publicação, reescreveu a si próprio
  sem BOM — o defeito do [ADR 0008](./docs/adr/0008-codificacao-de-arquivo.md),
  agora auto-infligido, e o portão 7 reprovou no primeiro commit publicado. Na
  mesma execução, a substituição trocou o marcador de usuário pelo handle dentro
  da própria tabela de marcadores; a partir dali o script passaria a substituir o
  handle e a deixar o marcador nos arquivos que ainda o continham. A etapa passou
  a decidir o BOM pelos bytes originais do arquivo e a excluir o próprio script da
  varredura (`$PSCommandPath`), com
  `test_a_substituicao_de_marcadores_nao_corrompe_o_proprio_script` fixando as
  duas invariantes. O defeito só era visível **depois** da primeira execução real:
  um clone novo, sem marcador substituído, não o reproduz.
- `tests/test_metadados.py` classificava o handle do GitHub e o nome do titular
  como *marcadores de publicação*, e não como o resultado da substituição. Com
  isso, o teste exigia encontrar o handle dentro do script e **aprovava** a tabela
  de marcadores já substituída — um teste que fixa o valor por acidente mascara a
  falha que deveria pegar. `ARQUIVOS_QUE_DESCREVEM_O_MARCADOR` foi removido junto
  com a última dívida que ele descrevia.

---

## [1.0.0] — 2026-09-18

Primeira versão. Estabelece o material editorial dos 21 dias e a infraestrutura
que o produz, verifica e atesta.

### Adicionado — conteúdo

- `Agenda-Diaria.md` e `Agenda-Diaria.html` — ciclo de 21 dias, com data, dia da
  semana, horário, formato, imagens, roteiro completo dos stories, hashtags e
  bloco de stories por dia.
- `imagens/` — 46 PNGs: 19 em 1080×1350 (feed retrato), 15 em 1080×1080 (feed
  quadrado), 5 stories em 1080×1920, 1 reel em 1080×1920 e 6 prévias
  `00-PREVIEW-*`. Todas em RGB, com **zero metadados EXIF**.
- `galeria.html` — galeria local das artes.
- `site/` — 53 arquivos publicados: página pública, área de trabalho com agenda,
  artes, kit e posts, com 40 imagens em `site/imagens/`.

### Adicionado — infraestrutura

- `gerar_agenda.py` — gera `Agenda-Diaria.md` e
  `Agenda-Diaria.html` a partir das tabelas de pauta. Fonte única do conteúdo:
  `INICIO`, `HASHTAGS`, `build_dias()`, `pacote()`, `quote()`.
- `gerar_imagens.py` — gera as 46 artes a partir das pautas, usando
  Pillow. Saída em RGB sem metadados de câmera.
- `preparar_site.py` — espelha os artefatos para `site/`, normaliza
  nomes de arquivo e ajusta a resolução de caminho do site.
- `scripts/ciclo.py` — cálculo do dia do ciclo em Python.
  **Motivo:** a lógica de "que dia é hoje" existia **apenas como JavaScript dentro
  de `Agenda-Diaria.html`**. Um conteúdo gerado em Python com a lógica de
  navegação em JavaScript é uma assimetria que nenhum teste alcança. O módulo
  importa `INICIO` e `pacote` de `gerar_agenda`, sem duplicar conteúdo.
- `scripts/entregar-do-dia.py` — CLI do pacote do dia, para reuso em
  script ou automação.
- `tests/` — 4 módulos de teste: `test_ciclo.py`, `test_guardrails.py`,
  `test_artefatos.py`, `test_governanca_de_dados.py`.

### Adicionado — governança

- `quality/guardrails.toml` — 12 regras proibidas bloqueantes, 14
  marcadores de negação com janela de 2 linhas, 2 exceções justificadas com
  `aprovado_em`, 3 termos obrigatórios, escopo de varredura declarado.
- `quality/pii.toml` — 11 padrões (6 críticos, 5 inventariados) e base legal
  declarada.
- `scripts/verificar_conteudo.py` — **portão 1**.
- `scripts/verificar_pii.py` — **portão 2**.
- `scripts/gerar_manifesto.py` — **portão 3**.
- `manifest/artefatos.sha256` — 164 arquivos, em formato compatível com
  `sha256sum -c`. O hash raiz e o total de bytes vão na mensagem do commit e na
  anotação da tag, nunca em arquivo versionado: qualquer literal de agregado
  global fica obsoleto no instante em que é salvo.
- `manifest/artefatos.json` — o mesmo registro em formato legível por máquina.
- `manifest/inventario-pii.json` — 191 ocorrências de dado pessoal: 73 links de
  WhatsApp, 67 nomes da titular, 26 perfis sociais, 25 telefones. **Zero
  críticas.**
- `docs/governanca-de-dados.md` — a política de dado pessoal em linguagem humana.
- 6 ADRs: geradores na raiz, salvaguardas como código, versionar o build do site,
  governança de dados como código, manifesto de integridade, licença dupla. O
  sétimo, sobre fim de linha canônico, veio depois — ver `[Não publicado]`.
- `docs/arquitetura.md`, `docs/portoes-de-qualidade.md`,
  `docs/catalogo-de-artefatos.md`, `docs/reprodutibilidade.md`,
  `docs/contexto-de-pesquisa.md`, `docs/roadmap.md`.
- Licença dupla: `LICENSE` (índice), `LICENSE-CODE` (MIT) e `LICENSE-CONTENT`
  (CC BY-NC-ND 4.0).

### Corrigido

- `promessa_de_resultado` não detectava "resultado garantido". Cinco variantes
  passaram a ser cobertas.
- `prazo_terapeutico` não detectava "em 30 dias" nem "em um mês". Quatro formas de
  prazo passaram a ser cobertas.
- O marcador de negação não cobria conjugações — "não fazemos" escaparia da
  detecção. Passou a reconhecer radicais verbais com sufixo variável.
- Falso positivo: `@dataclass` era lido como perfil social. Regra de ruído
  `decorador_python` adicionada.
- Falso positivo: `site/.vercelignore` era tratado como caminho sensível porque
  contém a substring `.vercel`. O teste passou a comparar **componentes de
  caminho** (`Path(...).parts`), não substring.
- Divergência registrada: o telefone aparece em duas formas —
  `(79) 9 9816-9562`, nacional e com o nono dígito, no corpo do conteúdo; e
  `+55 79 9816-9562`, no metadado schema.org de `site/index.html`, **sem** o nono
  dígito. O portão 2 reporta o casamento sem o código de país, o que dá 8
  ocorrências dessa forma — 7 delas na documentação da própria divergência. Confirmado ser **uma única linha telefônica**; a correção  depende da titular e está em
  [`docs/roadmap.md`](./docs/roadmap.md). Ver
  [`docs/governanca-de-dados.md`](./docs/governanca-de-dados.md#5-divergências-conhecidas).

### Notas de compatibilidade

- Python 3.11 ou superior. A suíte foi executada em Python 3.14.7 no Windows; a
  matriz da CI cobre 3.11, 3.12 e 3.13, versões ainda não medidas localmente.
- Dependência única de execução: `Pillow>=10,<13`.
- Os geradores resolvem caminhos a partir de `dirname(__file__)` e **precisam
  permanecer na raiz**. Movê-los quebra o fluxo da titular — ver
  [ADR 0001](./docs/adr/0001-geradores-na-raiz.md).

---

## 6. As regras editoriais invioláveis

Quatro regras estão fora do escopo de qualquer negociação, em qualquer versão.
Elas são executáveis e a CI reprova a violação.

| Etiqueta | Regra |
|---|---|
| **R-1** | A titular é **psicanalista**, não psicóloga. Nunca escrever "Psicóloga", "CRP", "psicoterapia" ou "tratamento psicológico" |
| **R-2** | Nunca prometer cura, prazo ou resultado. Nunca "vencer o autismo" |
| **R-3** | A escuta é da **mãe**, não do filho |
| **R-4** | Nunca usar nome, foto ou história de paciente |

Uma versão que viole qualquer destas não é uma versão com defeito — é
incompatível por definição, e não seria publicada. Não existe entrada neste
changelog, em nenhuma versão futura, que relaxe R-1 a R-4.

---

## Dívidas conhecidas

Não são defeitos, são limites declarados. O registro completo, com critério de
aceitação, está em [`docs/roadmap.md`](./docs/roadmap.md). As que afetam o uso
imediato do material:

| # | Dívida |
|---|---|
| D-02 | ✅ Resolvida em 2026-09-18 — `LICENSE-CODE` e `CITATION.cff` nomeiam Victor de Melo |
| D-03 | Telefone e handle duplicados em 3 arquivos |
| D-05 | `docs/`, `scripts/` e `tests/` ficam fora do escopo da varredura de conteúdo |
| D-10 | Hashtags contêm `#sergipe` e `#aracaju` em vez da cidade de atuação |
| — | Valor da sessão (seção 10-B do kit) ainda não definido nem publicado |

---

[Não publicado]: https://github.com/luanvsky/kit-instagram-maes-atipicas/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/luanvsky/kit-instagram-maes-atipicas/releases/tag/v1.0.0
