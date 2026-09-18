# Governança do projeto

> **O que este documento é.** Quem decide o quê, como uma decisão é tomada e
> registrada, e por que algumas decisões são deliberadamente difíceis de mudar.
> Existe porque um repositório que publica em nome de uma pessoa real precisa
> deixar explícito quem responde por quê.

---

## 1. O traço que define este projeto

A maior parte dos repositórios de software é governada por consenso técnico:
quem entende mais do código decide. Este projeto não pode funcionar assim, porque
há **duas autoridades distintas** e elas não são intercambiáveis:

| Autoridade | Sobre o quê | Quem exerce |
|---|---|---|
| **Autoral** | Todo o conteúdo: textos, pautas, artes, tom, identidade | A titular do serviço |
| **Técnica** | Pipeline, testes, portões, integridade, documentação de engenharia | Quem mantém o repositório |

A autoridade autoral **não é negociável por mérito técnico**. Um contribuidor não
pode decidir que uma pauta é melhor reescrita, nem que uma promessa de resultado
"é só uma figura de linguagem". Isso não é excesso de zelo: o conteúdo é
publicado em nome de uma profissional identificada, e cada palavra é uma afirmação
que ela faz sobre o próprio trabalho.

A autoridade técnica **não se estende ao conteúdo**. Quem mantém o repositório não
decide o que a titular comunica às mães.

É por isso que as salvaguardas são **executáveis** em vez de negociadas. Elas
retiram da mesa de revisão uma discussão que não deveria existir a cada pull
request.

---

## 2. Papéis

### 2.1 Titular do conteúdo

**Diana Santos de Melo** — psicanalista, autora do material.

| Decide | Não decide |
|---|---|
| Todo o conteúdo editorial | A arquitetura do pipeline |
| Tom, voz, pautas, calendário | Quais portões existem e o que reprovam |
| Valor do serviço (seção 10-B do kit) | Formato do manifesto de integridade |
| Cidade de atuação nas hashtags | Estrutura do repositório |
| Publicar ou não um material aprovado | |

A titular é a **única pessoa que pode aprovar uma exceção de guardrail** que afete
o conteúdo, porque a exceção é uma afirmação sobre a prática profissional dela.

### 2.2 Mantenedor

Nomeado em [`.github/CODEOWNERS`](./.github/CODEOWNERS).

| Decide | Não decide |
|---|---|
| Arquitetura e estrutura do repositório | Conteúdo editorial |
| Que portões existem e o que reprovam | Exceções que afetem afirmação profissional |
| Alterações em `quality/` e `manifest/` | Valor do serviço |
| Aceitar ou recusar contribuição técnica | Publicar material não aprovado pela titular |

Responsabilidades operacionais: revisar pull requests, manter a CI funcionando,
responder relatórios de segurança, manter o roadmap atualizado, e **regerar o
manifesto quando a alteração é intencional**.

### 2.3 Contribuidor

Qualquer pessoa que abra issue ou pull request. Sem autoridade formal; com
autoridade de argumento. Um contribuidor pode contestar qualquer decisão abrindo
uma issue com argumento técnico, e a contestação é considerada.

---

## 3. Como uma decisão é tomada

### 3.1 Decisões que não exigem processo

Alterações dentro do escopo de um ADR existente, correções de defeito, adições de
teste e melhorias de documentação seguem o fluxo normal de pull request descrito
em [`CONTRIBUTING.md`](./CONTRIBUTING.md).

### 3.2 Decisões que exigem ADR

Uma decisão é estrutural — e exige um Architecture Decision Record em
[`docs/adr/`](./docs/adr/) — quando satisfaz qualquer destes critérios:

- muda o que o projeto **afirma sobre si mesmo** (as propriedades garantidas);
- altera o fluxo de trabalho da titular;
- adiciona ou remove uma dependência obrigatória;
- muda o formato ou o escopo dos artefatos de atestação;
- contradiz um ADR existente.

O ADR é escrito **no mesmo pull request** da implementação, nunca depois. O
formato é o dos sete existentes: contexto, problema, decisão, consequências
(incluindo as negativas) e verificação. **Um ADR que só lista vantagens está
incompleto.**

Um ADR aceito não é imutável. Ele é superseded por outro ADR: o novo documento
explica por que a decisão anterior deixou de valer. Apagar o ADR antigo destrói a
parte mais útil do registro.

### 3.3 Decisões que exigem a titular

| Decisão | Por quê |
|---|---|
| Aprovar exceção de guardrail que afete afirmação profissional | É afirmação sobre a prática dela |
| Publicar material que altere a identidade do serviço | Idem |
| Alterar o valor do serviço | Decisão de negócio |
| Alterar cidade de atuação nas hashtags | Decisão de negócio |
| Adicionar qualquer dado pessoal novo ao material | É o dado dela |
| Alterar a base legal declarada em `quality/pii.toml` | É a responsabilidade legal dela |

### 3.4 Decisões que exigem consenso de ambas as autoridades

- Alterar o escopo do serviço retratado no material;
- Remover uma salvaguarda existente;
- Publicar conteúdo que dependa de uma exceção de guardrail.

---

## 4. Caminhos protegidos

`CODEOWNERS` exige aprovação de mantenedor em caminhos específicos. Não é
burocracia: cada caminho é um lugar onde uma alteração muda **o que o projeto
garante**.

| Caminho | O que ele impõe |
|---|---|
| `.github/workflows/**` | A CI é o que executa os portões. Alterá-la pode desligá-los |
| `quality/**` | As políticas éticas e de dados pessoais |
| `manifest/**` | Os registros de decisão. Alterá-los afirma "isto é conhecido e aceito" |
| `docs/governanca-de-dados.md` | A política de dados pessoais em linguagem humana |
| `LICENSE*`, `CITATION.cff` | Licenciamento e atribuição |
| `scripts/verificar_*.py` | Os verificadores. Enfraquecê-los enfraquece tudo |

### A proteção mais importante

`manifest/inventario-pii.json`. É o arquivo que registra "estas 191 ocorrências de
dado pessoal são conhecidas e aceitas". Alguém que consiga regerá-lo sem revisão
consegue dissolver o controle de dados pessoais do projeto inteiro, sem tocar em
nenhum outro arquivo.

É por isso que a regra de revisão é explícita e aparece em três documentos: a
alteração da linha de base **não é um ato técnico, é um ato de decisão**. Quem a
faz está afirmando que o dado novo é aceitável.

---

## 5. O conflito declarado entre transparência e proteção de dados

Este projeto vive um conflito real que não resolve, e seria desonesto fingir o
contrário:

- **O material precisa divulgar** o nome e o telefone da titular, ou não serve
  para nada.
- **A LGPD manda proteger** dado pessoal, e a proteção inclui minimização.

A resolução adotada é **operacionalizadora, não jurídica**: em vez de decidir se
o dado pode existir, o projeto registra **que ele existe**, sob qual base legal,
com qual finalidade, e passa a reprovar qualquer crescimento não decidido.

Isso transfere a decisão jurídica interpretativa para uma decisão humana
registrada, e transfere a **execução** da decisão para um teste. É a tese de
[`docs/contexto-de-pesquisa.md`](./docs/contexto-de-pesquisa.md).

Essa escolha tem uma consequência que precisa ser dita: **a linha de base de PII
tem força de decisão jurídica dentro deste projeto.** Quem a aprova está,
na prática, ratificando a base legal declarada. Por isso ela exige mantenedor.

---

## 6. Conflito de interesse

| Situação | Regra |
|---|---|
| A alteração beneficia quem a propõe comercialmente | Declarar no PR |
| A alteração é de quem mantém o repositório | Ainda exige revisão de outra pessoa em caminho protegido |
| A alteração afeta a titular e é proposta por ela | Aprovação do mantenedor ainda necessária nos caminhos técnicos |
| Divergência entre titular e mantenedor | A autoridade autoral prevalece sobre conteúdo; a técnica, sobre pipeline. Não há arbitragem hierárquica |

A última linha é o caso sem precedente: se a titular quiser conteúdo que o
mantenedor considera arriscado, e a salvaguarda for verificável, a CI resolve. Se
não for verificável, a decisão é da titular e o mantenedor registra a
discordância em um ADR.

---

## 7. Encerramento e continuidade

Um projeto que publica em nome de uma pessoa precisa de um plano para quando quem
mantém não estiver mais disponível.

| Situação | Procedimento |
|---|---|
| Mantenedor indisponível por prazo indeterminado | A titular pode nomear outro mantenedor ou tornar o repositório somente-leitura |
| Fim do serviço | Repositório arquivado; página pública despublicada separadamente; o histórico permanece |
| Sucessão | Novo mantenedor indicado em `CODEOWNERS`, e um ADR registra a mudança |

O material permanece licenciado conforme [ADR 0006](./docs/adr/0006-licenca-dupla.md)
independentemente de o projeto estar ativo: o conteúdo continua sendo da titular.

---

## 8. Revisão deste documento

Este documento é revisado quando muda quem decide, quando um papel novo aparece,
ou quando um caso concreto revelar que a atribuição de autoridade estava ambígua.
A revisão mais recente é a que vale.

---

## Leitura relacionada

- [`CONTRIBUTING.md`](./CONTRIBUTING.md) — como contribuir na prática
- [`docs/adr/`](./docs/adr/) — as decisões registradas
- [`docs/governanca-de-dados.md`](./docs/governanca-de-dados.md) — a política de dados
- [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md) — conduta esperada
- [`.github/CODEOWNERS`](./.github/CODEOWNERS) — os caminhos protegidos
