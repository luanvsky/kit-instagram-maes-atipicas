# Contexto de pesquisa

> **Ponte entre este repositório e a linha de pesquisa em governança de dados e
> transparência para a contabilidade pública.**
>
> Este documento existe porque o projeto não é apenas um kit de conteúdo. Ele é
> um **estudo de caso controlado e de escala reduzida** de um problema que a
> pesquisa aplicada em governança de dados enfrenta em escala grande: como
> garantir que um dado que circula é o dado que foi autorizado, que sua
> proveniência é conhecida e que sua integridade é demonstrável — quando quem
> opera o sistema não é especialista e o volume é alto demais para inspeção
> manual.

---

## 1. O problema comum, em dois tamanhos

Um ente público publica milhares de atos, contratos, empenhos e prestações de
contas. Uma profissional autônoma publica um ciclo de 21 dias de conteúdo. A
diferença é de escala e de domínio. **O problema estrutural é o mesmo:**

| Pergunta | Contabilidade pública | Este projeto |
|---|---|---|
| O que foi publicado corresponde ao que foi autorizado? | Balanço publicado × balanço aprovado | Agenda no ar × agenda aprovada |
| De onde o dado veio? | Proveniência do lançamento | Fonte editorial do post |
| Dá para provar que não mudou? | Assinatura, hash, trilha de auditoria | SHA-256 + manifesto |
| Quem pode alterar, e sob qual controle? | Competência e alçada | `CODEOWNERS` + revisão |
| Que dado pessoal existe, e sob qual base legal? | LGPD no setor público | LGPD no serviço privado |
| O que acontece quando a regra é violada? | Ressalva, glosa, TCE | `exit 1` na CI |

A contribuição deste repositório à linha de pesquisa **não é a escala**. É que
aqui é possível **ver o mecanismo inteiro** — cada arquivo, cada decisão, cada
teste — e observar se ele funciona quando implementado por uma pessoa, para um
caso real, sem equipe de TI. É a mesma razão pela qual se estuda um protótipo
antes de instrumentar um sistema em produção.

---

## 2. Quatro propriedades transferíveis

Este projeto implementa, em escala de brinquedo, quatro propriedades que a
literatura de governança de dados trata como requisitos de sistemas de
informação. Cada uma tem um artefato concreto aqui, e cada uma tem um
correspondente no mundo da contabilidade pública.

### 2.1 Proveniência — *de onde veio este dado*

**Aqui.** [`docs/catalogo-de-artefatos.md`](catalogo-de-artefatos.md) classifica
cada arquivo em cinco naturezas: **fonte**, **derivado**, **espelho**,
**atestado**, **publicado**. Um arquivo derivado tem exatamente um produtor
declarado. `Agenda-Diaria.md` é produzido por `gerar_agenda.py`; `site/kit.md` é
espelho byte-idêntico de `Kit-Instagram-*.md`.

**Por que importa.** A pergunta "posso editar este arquivo?" — que na prática
pública se traduz em "posso alterar este lançamento?" — deixa de ser ambígua. A
resposta está escrita. Editar um derivado à mão não é erro de digitação: é a
criação de uma divergência que a próxima execução vai apagar.

**Transferência.** Todo dado em um sistema de informação contábil deveria ter
proveniência declarada, não inferida. A classificação fonte/derivado é o mínimo
viável: saber se o que se está olhando é o documento ou uma transformação dele.
Sem isso, não há como distinguir uma correção de uma adulteração.

### 2.2 Auditabilidade — *dá para verificar sem confiar em ninguém*

**Aqui.** `manifest/artefatos.sha256`, no formato `sha256sum -c`. São 165 linhas
que qualquer pessoa verifica com a ferramenta do sistema operacional. O formato
foi escolhido **contra** um formato proprietário exatamente por isso: um formato
próprio exigiria que quem audita confiasse no código de quem produziu o
manifesto (ver [ADR 0005](adr/0005-manifesto-de-integridade.md)).

**Por que importa.** Auditabilidade não é a existência de um registro. É a
**independência** do mecanismo de verificação. Um atestado que só pode ser lido
pela ferramenta do atestante não é auditabilidade — é declaração de intenção.

**Transferência.** Este é o ponto de contato mais direto com a linha de pesquisa
em transparência. Portais de transparência publicam dados; poucos publicam
**provas de integridade verificáveis com ferramentas de terceiros**. A diferença
entre publicar um arquivo e publicar um arquivo com sua impressão digital
verificável é a diferença entre divulgação e auditabilidade.

### 2.3 Rastreabilidade — *o que estava no ar naquele dia*

**Aqui.** O material publicado é versionado — inclusive o build de `site/`
(ver [ADR 0003](adr/0003-versionar-o-build-do-site.md)). A pergunta "o que estava
publicado em 03/10/2026?" tem uma resposta exata: `git show`.

**Por que importa.** Um sistema que só mostra o estado atual não permite
auditoria. Auditoria é uma operação **retrospectiva**: compara o que foi
autorizado com o que foi feito, em um momento passado.

**Transferência.** É o mesmo requisito que sustenta a comparação entre uma
prestação de contas publicada e sua versão anterior. Sem versionamento, não há
como estabelecer o que mudou, quando e por quê — e a análise se reduz a uma
fotografia sem linha de base.

### 2.4 Integridade de dados pessoais — *o que existe e por quê*

**Aqui.** `quality/pii.toml` + `manifest/inventario-pii.json` +
`tests/test_governanca_de_dados.py`. A política não exige ausência de dado
pessoal — exige que **todo dado pessoal presente seja conhecido, classificado e
monitorado**. O que reprova a integração contínua é o **delta** em relação à
linha de base aprovada.

Adotou-se a distinção em três níveis:

| Nível | Comportamento | Correspondente em dados públicos |
|---|---|---|
| `critico` | Nunca pode existir, nem se inventariado | Dado que a LGPD proíbe divulgar mesmo em contexto de transparência |
| `inventariado` | Existe por decisão; reprova se **crescer** | Dado pessoal cuja divulgação tem base legal declarada (ex.: art. 7º, §3º da LAI) |
| ruído | Padrão estrutural que parece dado pessoal | Falso positivo, documentado para que o alarme continue sendo levado a sério |

A tese operacional, que é a contribuição conceitual deste projeto:

> Dado pessoal **inventariado** é governança.
> Dado pessoal **desconhecido** é incidente.

**Por que importa.** Há um conflito real e não resolvido entre transparência e
proteção de dados: a LAI manda divulgar, a LGPD manda proteger, e a
compatibilização é interpretativa. Este projeto **não resolve o conflito** — ele
o **operacionaliza**. Transforma uma decisão jurídica interpretativa em uma linha
de base versionada que um teste consegue impor. A decisão continua humana; o
cumprimento da decisão deixa de ser.

**Transferência.** Este é, na avaliação deste projeto, o mecanismo de maior valor
para a linha de pesquisa. Órgãos públicos têm dificuldade em tratar dado pessoal
porque a regra é interpretativa e o volume é grande. A estrutura proposta —
**política declarativa + linha de base aprovada + teste que reprova o delta** — é
transferível para portais de transparência, ouvidorias e sistemas de
transparência ativa, sem exigir que cada analista reconheça dado pessoal caso a
caso.

---

## 3. O que este projeto faz que a pesquisa pode examinar

Cinco observações empíricas, todas verificáveis executando os comandos
indicados:

### 3.1 Regra em prosa é incompleta, e só a execução revela

Os guardrails foram escritos como configuração com dois conjuntos de teste: 12
violações sintéticas que **devem** ser detectadas e 7 negações legítimas que
**não podem** ser bloqueadas. Na primeira execução, os testes encontraram três
lacunas reais na especificação em prosa:

| Lacuna | Forma que escapava |
|---|---|
| `promessa_de_resultado` | "resultado garantido" — ordem invertida |
| `prazo_terapeutico` | "em 30 dias", "em um mês" — numerais escritos |
| Marcadores de negação | "não fazemos" — conjugação não coberta |

Estavam corretas na prosa e incompletas na execução. É o argumento empírico deste
projeto: **a especificação de conformidade que não é executável não é auditável**,
porque não há como saber se está sendo cumprida.

**Verificação**: `python -m pytest tests/test_guardrails.py -k sintetica`

### 3.2 Falso positivo é o modo de falha dominante, não o falso negativo

A regra de detecção de nome de terceiro é a única que o corpus real poderia
disparar por acidente. A primeira versão usava correspondência insensível a
maiúsculas e produziu **seis falsos positivos**. Um portão que grita errado é
desligado em uma semana, e um portão desligado tem sensibilidade zero.

A consequência prática: **projetar para o falso positivo é projetar para a
sobrevivência do controle**. A lista de ruído (`@dataclass`, `@` de sintaxe) e a
janela de negação de 2 linhas existem por isso.

**Verificação**: `python -m pytest tests/test_guardrails.py -k negacao`

### 3.3 A decisão mais importante era a única não testável

A lógica de "que dia é hoje" existia **apenas como JavaScript dentro do HTML
gerado**. Não havia como perguntar "e se hoje for 07/10/2026?" sem abrir um
navegador. A decisão de maior impacto operacional — o que publicar hoje — era a
única sem cobertura de teste.

A correção não foi escrever testes para o JavaScript. Foi **extrair a lógica para
a linguagem em que o resto do sistema é escrito** (`scripts/ciclo.py`), sem
duplicar o conteúdo: `ciclo.py` importa `INICIO`, `CICLO` e `build_dias` de
`gerar_agenda.py`.

**Transferência.** Vale como observação metodológica: em sistemas de informação
pública, é comum que a regra de negócio mais consequente esteja embutida na
camada de apresentação, onde não é testável nem auditável.

**Verificação**: `python -m pytest tests/test_ciclo.py`

### 3.4 Determinismo é condição necessária para que a integridade signifique algo

Um manifesto de integridade só é informativo se a geração for
**determinística**. Se regenerar o material produzisse bytes diferentes a cada
execução, uma divergência no manifesto não significaria nada — seria ruído.

Isso foi verificado, não presumido:
`test_gerador_de_agenda_e_deterministico` regera em diretório temporário e
compara. O `pyproject.toml` fixa `Pillow>=10,<13` por esse motivo: dentro da
faixa maior, o layout é estável.

**Transferência.** *Antes de exigir prova de integridade, é preciso garantir
reprodutibilidade.* Assinar um artefato não-determinístico é assinar ruído.

### 3.5 O limite do que o mecanismo detecta está declarado, não escondido

| Limite | Mitigação existente | Seção |
|---|---|---|
| Varredura textual não vê dentro de imagens | Verificação de EXIF (zero em 46 PNGs) | §7 de [`governanca-de-dados.md`](governanca-de-dados.md) |
| Detecção lexical não pega eufemismo inédito | Revisão humana como última linha | §7 de [`portoes-de-qualidade.md`](portoes-de-qualidade.md) |
| `docs/` não é varrido (precisa citar os termos) | Brecha declarada no roadmap | §3 de [`portoes-de-qualidade.md`](portoes-de-qualidade.md) |
| O histórico do Git preserva dado removido | Nunca introduzir aqui o que não pode permanecer | §7 de [`governanca-de-dados.md`](governanca-de-dados.md) |
| A linha de base pode ser regerada sem justificativa | `CODEOWNERS` exige aprovação | §5 de [`governanca-de-dados.md`](governanca-de-dados.md) |

A escolha de **declarar os limites** em vez de omiti-los é metodológica. Um
controle cujo alcance não é conhecido é um controle cuja eficácia não pode ser
avaliada — e é exatamente essa avaliação que uma pesquisa de governança de dados
precisa poder fazer.

---

## 4. Agenda de pesquisa sugerida

Cinco perguntas que este caso permite formular. A primeira é a que este
repositório já evidencia; as demais são propostas.

1. **A linha de base versionada reduz o vazamento de dado pessoal em portais
   públicos?** Este projeto demonstra que o mecanismo é implementável por uma
   pessoa sem equipe de TI. A questão aberta é se o **delta** — e não a
   proibição — é o gatilho de controle mais eficaz para conformidade.
2. **Qual é o custo de falso positivo que torna um controle de conformidade
   abandonado?** Aqui a evidência é anedótica (seis falsos positivos levaram à
   correção da regra). A questão é quantificável: qual taxa de falso positivo
   precede o abandono?
3. **Padrões de metadados para proveniência de conteúdo derivado.** Este projeto
   usa catálogo estático (Markdown) e manifesto (SHA-256). W3C PROV e DQV tratam
   do mesmo problema com mais formalismo. A comparação custo/benefício em
   contextos de baixa capacidade técnica é uma lacuna.
4. **Como conciliar transparência ativa e proteção de dados de forma
   auditável?** O conflito LAI × LGPD é interpretativo. A estrutura
   *política + linha de base + delta* é uma **operacionalização** da decisão,
   não uma solução do conflito. Formalizar isso é trabalho em aberto.
5. **Assinatura verificável por terceiros em portais públicos.** Este projeto
   usa o formato `sha256sum -c` justamente para que a verificação não dependa do
   produtor. A adoção de formatos abertos de atestado em portais de
   transparência é uma questão de desenho institucional.

---

## 5. Mapeamento para objetos de pesquisa conhecidos

Este projeto toca, sem pretender esgotá-los, os seguintes objetos:

| Objeto | Onde aparece aqui |
|---|---|
| Proveniência de dados | Catálogo de artefatos, classificação fonte/derivado/espelho |
| Qualidade de dados | Determinismo verificado; detecção de divergência de telefone |
| Metadados e catálogo de dados | `manifest/artefatos.json`, `manifest/inventario-pii.json` |
| Trilha de auditoria | Versionamento de artefatos + manifesto + `git show` |
| Privacidade e proteção de dados | `quality/pii.toml`, base legal declarada |
| Transparência ativa | `site/index.html` indexável; política de indexação declarada |
| Reprodutibilidade | Determinismo testado; verificação independente de ferramenta |
| Conformidade automatizada | Quatro portões na CI, nenhum com julgamento humano |

---

## 6. Como citar este projeto

O arquivo [`CITATION.cff`](../CITATION.cff) está em formato Citation File Format,
aceito pelo GitHub e importável por gerenciadores de referência. A citação deve
atribuir a autoria do **conteúdo** à titular do serviço e a autoria da
**infraestrutura de engenharia** conforme declarado no próprio arquivo.

---

## 7. O que este projeto não é

Limites declarados, para evitar uso indevido:

- **Não é um estudo de caso com dados de terceiros.** Nenhum dado de cliente,
  sessão ou paciente existe neste repositório. É uma condição de projeto, não
  uma casualidade.
- **Não é generalizável estatisticamente.** É um caso único, examinado em
  profundidade. Serve para gerar hipóteses e demonstrar viabilidade, não para
  estimar prevalência.
- **Não é uma implementação de referência de LGPD.** É um controle técnico
  específico dentro de um escopo pequeno. Não cobre consentimento, transferência
  internacional, encarregado de dados nem resposta a incidentes.
- **Não tem valor jurídico.** A base legal citada é a interpretação dos autores.
  Um parecer jurídico é outra coisa.
- **O mecanismo é escalável; a implementação não foi escalada.** `pii.toml` tem
  11 padrões e o corpus tem 52 arquivos. Se funcionaria com 500 mil documentos é
  uma pergunta empírica em aberto — e está na agenda da seção 4.

---

## Leitura relacionada

- [`governanca-de-dados.md`](governanca-de-dados.md) — a política de dados pessoais
- [`portoes-de-qualidade.md`](portoes-de-qualidade.md) — os controles executáveis
- [`reprodutibilidade.md`](reprodutibilidade.md) — o contrato de reconstrução
- [`adr/0004-governanca-de-dados-como-codigo.md`](adr/0004-governanca-de-dados-como-codigo.md) — a decisão central
- [`roadmap.md`](roadmap.md) — o que muda a seguir
