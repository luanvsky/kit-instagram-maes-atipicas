<div align="center">

# Kit Instagram — Mães Atípicas

### Pipeline editorial auditável para o perfil profissional de uma psicanalista

**Geração determinística · Salvaguardas éticas como código · Governança de dados pessoais**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Licença do código](https://img.shields.io/badge/c%C3%B3digo-MIT-3DA639.svg)](./LICENSE-CODE)
[![Licença do conteúdo](https://img.shields.io/badge/conte%C3%BAdo-CC%20BY--NC--ND%204.0-EF9421.svg)](./LICENSE-CONTENT)
[![Portões](https://img.shields.io/badge/port%C3%B5es-4%20bloqueantes-critical.svg)](./docs/portoes-de-qualidade.md)
[![Artefatos](https://img.shields.io/badge/artefatos%20atestados-165-informational.svg)](./manifest/artefatos.json)
[![Determinismo](https://img.shields.io/badge/gera%C3%A7%C3%A3o-determin%C3%ADstica%20verificada-success.svg)](./docs/reprodutibilidade.md)

[**Arquitetura**](./docs/arquitetura.md) ·
[**Portões de qualidade**](./docs/portoes-de-qualidade.md) ·
[**Governança de dados**](./docs/governanca-de-dados.md) ·
[**Reprodutibilidade**](./docs/reprodutibilidade.md) ·
[**Contexto de pesquisa**](./docs/contexto-de-pesquisa.md) ·
[**Roadmap**](./docs/roadmap.md)

</div>

---

## O que este repositório é

Um compilador de conteúdo. Uma única fonte de verdade declarativa — um ciclo
editorial de 21 dias em Python — é transformada em quatro produtos distintos:

| Produto | O que é | Quantidade |
|---|---|---|
| **Folha de rota** | `Agenda-Diaria.md` e `.html`: o que publicar em cada dia | 21 dias |
| **Artes** | PNGs prontos para feed e stories | 46 arquivos |
| **Site** | Vitrine pública (indexável) + área de trabalho (fora do Google) | 53 arquivos |
| **Pacote do dia** | Texto pronto para colar no WhatsApp, com link `wa.me` | por data |

E onde a maior parte da engenharia está: **cada salto entre produção e publicação
é vigiado por um portão de conformidade executável.**

```
        ┌──────────────────────────────────────────────────────────┐
        │  Dado pessoal INVENTARIADO é governança.                 │
        │  Dado pessoal DESCONHECIDO é incidente.                  │
        └──────────────────────────────────────────────────────────┘
```

Este é o princípio que organiza o projeto. Ele explica por que existe um
inventário de PII versionado, por que existe um manifesto SHA-256, por que os
guardrails éticos são configuração testada em vez de uma seção de regras em
Markdown — e por que o projeto é apresentado como estudo de caso em
[governança de dados e transparência](./docs/contexto-de-pesquisa.md).

---

## O problema que ele resolve

> A profissional é uma **psicanalista**, e escreve para mães atípicas. O material
> sai a cada ciclo: 21 dias, uma legenda, um bloco de hashtags e cinco stories
> por dia. São mais de cem peças textuais e 46 artes.

Três dificuldades reais, e como o projeto as trata:

**1. "O que eu publico hoje?"** — Resposta determinística, não decisão. O dia do
ciclo é uma função da data: `(dias_desde(17/09/2026) % 21) + 1`. Antes do início
do ciclo, o sistema devolve `None` em vez de inventar o dia 1. Ver
[`scripts/ciclo.py`](./scripts/ciclo.py).

**2. "Este texto pode ser publicado?"** — Não é pergunta para leitura humana
repetida 105 vezes. Doze salvaguardas bloqueantes verificam, a cada push, que o
material não atribui profissão incorreta, não promete cura nem prazo, não desloca
a escuta para o filho e não expõe terceiro. Ver
[`quality/guardrails.toml`](./quality/guardrails.toml).

**3. "O que está no ar é o que foi aprovado?"** — Manifesto de integridade com
165 arquivos e hash raiz, no formato `sha256sum -c`, verificável sem Python e sem
este repositório. Ver [`manifest/`](./manifest).

---

## Como a arquitetura se sustenta

<div align="center">

```mermaid
graph LR
    subgraph FONTE["Fonte de verdade"]
        G["gerar_agenda.py<br/>INICIO · CICLO=21<br/>HASHTAGS · build_dias()"]
    end

    subgraph LOGICA["Lógica de ciclo"]
        C["scripts/ciclo.py<br/>importa de gerar_agenda<br/>não duplica conteúdo"]
    end

    subgraph PRODUTO["Produtos"]
        MD["Agenda-Diaria.md"]
        HT["Agenda-Diaria.html"]
        PNG["imagens/<br/>46 PNGs"]
        SITE["site/<br/>53 arquivos"]
        CLI["entregar-do-dia.py<br/>pacote + wa.me"]
    end

    subgraph GATES["Portões de conformidade"]
        G0["0 · Fim de linha<br/>LF canônico"]
        G1["1 · Conteúdo<br/>12 regras éticas"]
        G2["2 · Dados pessoais<br/>linha de base + delta"]
        G3["3 · Integridade<br/>SHA-256"]
    end

    G --> MD
    G --> HT
    G --> C
    G --> PNG
    C --> CLI
    MD --> SITE
    PNG --> SITE
    G0 -.->|pré-condição| G1
    G0 -.->|pré-condição| G3
    G1 -.->|vigia| MD
    G1 -.->|vigia| HT
    G2 -.->|vigia| SITE
    G3 -.->|atesta| PRODUTO
```

</div>

O ponto arquiteturalmente importante está na seta `gerar_agenda.py → ciclo.py`:
existe **uma única declaração do ciclo** no projeto. `ciclo.py` importa `INICIO`,
`CICLO` e `build_dias()`; não redefine nada. Duplicar seria a alternativa fácil e
a causa raiz de toda divergência futura.

Detalhes completos em [`docs/arquitetura.md`](./docs/arquitetura.md).

---

## Início rápido

```bash
git clone <url-deste-repositorio>
cd Instagram-Maes-Atipicas

python -m pip install -r requirements-dev.txt
```

### Usar — o que a titular faz todos os dias

```bash
# O pacote do dia: cabeçalho, formato, imagens, legenda, hashtags, stories, link
python scripts/entregar-do-dia.py

# Um dia específico, por data ou por número do ciclo
python scripts/entregar-do-dia.py --data 2026-10-07
python scripts/entregar-do-dia.py --dia 21

# Só o texto, sem o link do WhatsApp
python scripts/entregar-do-dia.py --sem-link

# Saída estruturada, para outras ferramentas
python scripts/entregar-do-dia.py --json
```

Ou abra [`Agenda-Diaria.html`](./Agenda-Diaria.html): a página marca o dia de
hoje, copia o pacote com um clique e abre o WhatsApp com o texto já escrito.

### Gerar — o que muda o material

```bash
python gerar_agenda.py      # Agenda-Diaria.md + .html
python gerar_imagens.py     # 46 PNGs em imagens/
python preparar_site.py     # 53 arquivos em site/
python scripts/gerar_manifesto.py   # regera o manifesto e imprime o novo hash raiz
```

### Verificar — o que garante que está certo

```bash
make verificar      # os quatro portões de conformidade
make tudo           # lint + testes + os quatro portões — é o que a CI executa
```

No Windows, sem `make`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\verificar-tudo.ps1
```

O script roda o mesmo conjunto da CI em sete etapas — os quatro portões, `ruff
check .`, `ruff format --check .` e `pytest` — e devolve o mesmo código de saída.

---

## Os quatro portões

Nenhum deles depende de julgamento humano para passar. Nenhum deles pode ser
passado por engano.

| Portão | Comando | Reprova quando | Estado |
|---|---|---|---|
| **0 · Fim de linha** | `python scripts/normalizar_eol.py` | Um arquivo de texto está gravado em CRLF | `exit 0` — todo texto em LF |
| **1 · Conteúdo** | `python scripts/verificar_conteudo.py` | Uma salvaguarda editorial ou ética é violada | `exit 0` — 0 violações, 72 negações legítimas |
| **2 · Dados pessoais** | `python scripts/verificar_pii.py` | Aparece dado pessoal novo ou crítico | `exit 0` — 191 ocorrências inventariadas, 0 críticas |
| **3 · Integridade** | `python scripts/gerar_manifesto.py --verificar` | Um artefato publicado difere do aprovado | `exit 0` — 165 arquivos, hash raiz coerente |

O portão 0 é **pré-condição** dos outros, e não julgamento de conteúdo:
enquanto os arquivos não estiverem na forma canônica, a reprovação do portão 3
não distingue "o conteúdo mudou" de "o arquivo foi salvo em outro sistema" — e um
sinal que não se pode interpretar não é acionável. Ver
[ADR 0007](./docs/adr/0007-fim-de-linha-canonico.md).

### Portão 1 — as 12 salvaguardas

| `id` | Impede |
|---|---|
| `psicologa` · `crp` · `psicoterapia` · `tratamento_psicologico` | Atribuição de profissão e registro que a titular não possui |
| `terapia_do_filho` | Deslocar a escuta para a criança — a escuta é da **mãe** |
| `cura` · `vencer_autismo` · `promessa_de_resultado` · `prazo_terapeutico` | Qualquer promessa de cura, resultado ou prazo |
| `diagnostico_precoce` | Atribuição de competência diagnóstica |
| `antes_e_depois` | Prova visual de transformação, que é promessa de resultado por imagem |
| `exposicao_de_terceiro` | Nome, foto, história ou identificação de paciente |

**O que faz um portão ser levado a sério é que ele não grite errado.** Por isso
[`tests/test_guardrails.py`](./tests/test_guardrails.py) exercita as duas
metades: **12 violações sintéticas** que *devem* ser detectadas, e **7 negações
legítimas** que *não podem* ser bloqueadas — entre elas "não sou psicóloga, sou
psicanalista", que é conteúdo correto e desejável.

> **Os testes encontraram defeitos reais.** `promessa_de_resultado` não detectava
> "resultado garantido"; `prazo_terapeutico` não detectava "em 30 dias" nem "em
> um mês"; e os marcadores de negação não cobriam conjugações, de modo que "não
> fazemos" seria reportado como violação. Os três foram corrigidos. Ver
> [ADR 0002](./docs/adr/0002-salvaguardas-como-codigo.md).

### Portão 2 — a tese de governança de dados

| Nível | Comportamento |
|---|---|
| `critico` | Nunca pode existir — nem se estiver na linha de base |
| `inventariado` | Existe por decisão; reprova se **crescer** |
| ruído | Falso positivo documentado |

| Categoria | Ocorrências |
|---|---|
| `link_whatsapp` | 73 |
| `nome_da_titular` | 67 |
| `perfil_social` | 26 |
| `telefone_da_titular` | 25 |
| **Total** | **191 em 4 categorias · 0 críticas** |

Verificado: **não existe** CPF, cartão de crédito, credencial, e-mail, data de
nascimento, nome de terceiro, chave privada ou arquivo de segredo. Ver
[`docs/governanca-de-dados.md`](./docs/governanca-de-dados.md).

### Portão 3 — o que transforma "confie" em "verifique"

```bash
sha256sum -c manifest/artefatos.sha256
```

O formato foi escolhido **contra** um formato proprietário, exatamente para que a
verificação não dependa deste repositório nem de Python. Um atestado que só pode
ser lido pela ferramenta do atestante não é auditabilidade — é declaração de
intenção.

---

## Mapa do repositório

```
.
├── Agenda-Diaria.md · .html        produto: a folha de rota do ciclo         derivado
├── Kit-Instagram-*.md              fonte editorial: voz, pautas, regras      FONTE
├── Posts-Prontos-Para-Publicar.txt legendas em formato bruto                 FONTE
├── COMEÇAR-AQUI.txt                porta de entrada da titular               FONTE
├── galeria.html                    folha de contato navegável das artes      FONTE
│
├── gerar_agenda.py                 GERADOR 1 · fonte de verdade do ciclo
├── gerar_imagens.py                GERADOR 2 · 46 PNGs com Pillow
├── preparar_site.py                GERADOR 3 · transforma e copia para site/
│
├── scripts/                        ferramentas de engenharia
│   ├── ciclo.py                    fonte única da lógica de ciclo em Python
│   ├── entregar-do-dia.py          pacote do dia + link wa.me
│   ├── normalizar_eol.py           PORTÃO 0
│   ├── verificar_conteudo.py       PORTÃO 1
│   ├── verificar_pii.py            PORTÃO 2
│   ├── gerar_manifesto.py          PORTÃO 3 + geração do manifesto
│   ├── verificar-tudo.ps1          os quatro portões + lint + testes no Windows
│   └── publicar-no-github.ps1      publicação inicial, em um comando
│
├── quality/                        políticas executáveis — TOML, não código
│   ├── guardrails.toml             12 regras em 9 arquivos · 14 marcadores · 2 exceções
│   └── pii.toml                    11 padrões (6 críticos + 5 inventariados) · 5 ruídos
│
├── tests/                          5 módulos + conftest · um por eixo de risco
│   ├── test_ciclo.py               aritmética temporal e fronteiras
│   ├── test_guardrails.py          violação detectada E negação preservada
│   ├── test_artefatos.py           o publicado é o aprovado, byte a byte
│   ├── test_governanca_de_dados.py nada novo sem decisão
│   └── test_metadados.py           as declarações continuam coerentes entre si
│
├── manifest/                       registros de decisão, não relatórios
│   ├── artefatos.sha256            165 arquivos, formato sha256sum -c
│   ├── artefatos.json              mesmo conteúdo + hash raiz
│   └── inventario-pii.json         linha de base de dados pessoais
│
├── docs/                           arquitetura, governança, ADRs, roadmap
│   └── adr/                        8 registros de decisão de arquitetura
│
├── imagens/                        46 PNGs (40 publicadas + 6 prévias)       derivado
└── site/                           53 arquivos publicados                     derivado
```

Inventário arquivo a arquivo, com natureza e produtor declarados, em
[`docs/catalogo-de-artefatos.md`](./docs/catalogo-de-artefatos.md).

---

## Decisões registradas

Oito ADRs explicam por que a estrutura é esta. Vale ler antes de propor mudanças
estruturais.

| # | Decisão |
|---|---|
| [0001](./docs/adr/0001-geradores-na-raiz.md) | Geradores ficam na raiz, não em `src/` — é o fluxo da titular |
| [0002](./docs/adr/0002-salvaguardas-como-codigo.md) | Salvaguardas éticas são configuração executável e testada |
| [0003](./docs/adr/0003-versionar-o-build-do-site.md) | `site/` é versionado; `site/.vercel/` não |
| [0004](./docs/adr/0004-governanca-de-dados-como-codigo.md) | Dados pessoais governados por linha de base + delta |
| [0005](./docs/adr/0005-manifesto-de-integridade.md) | Integridade atestada em formato verificável por terceiros |
| [0006](./docs/adr/0006-licenca-dupla.md) | MIT no código, CC BY-NC-ND no conteúdo |
| [0007](./docs/adr/0007-fim-de-linha-canonico.md) | Fim de linha canônico (LF), com portão próprio |
| [0008](./docs/adr/0008-codificacao-de-arquivo.md) | UTF-8 sem BOM, exceto `.ps1` — o PowerShell 5.1 exige o BOM |

---

## Propriedades garantidas

Não são intenções. São verificadas a cada execução da CI.

| Propriedade | Verificação |
|---|---|
| Uma única declaração do ciclo no projeto | `ciclo.py` importa; não redefine |
| A geração é determinística | `test_gerador_de_agenda_e_deterministico` |
| As artes não carregam EXIF | `test_pngs_sao_rgb_e_sem_metadados_de_camera` — 46 arquivos |
| Fontes e espelhos coincidem | `test_kit_publicado_e_igual_a_fonte` |
| O publicado é o aprovado | `test_manifesto_confere_com_os_artefatos` |
| Todo texto está na forma canônica de fim de linha | `scripts/normalizar_eol.py` — portão 0 |
| Os quatro portões rodam na CI, no `Makefile` e no atalho de Windows | `test_a_ci_executa_os_quatro_portoes` e os dois testes de paridade |
| Zero dado pessoal crítico | `test_inventario_nao_tem_dado_critico` |
| Nenhum segredo versionado | `test_nenhum_arquivo_de_segredo_versionado` |
| A área de trabalho está fora do Google | `test_robots_bloqueia_a_area_de_trabalho` |

---

## Regras que não podem ser quebradas

Estas não são convenções de estilo. São condições de exercício profissional e de
proteção de terceiros. Violá-las é reprovar a CI.

| # | Regra |
|---|---|
| 1 | Diana é **psicanalista**, não psicóloga. Nunca escreva "Psicóloga", "CRP", "psicoterapia" ou "tratamento psicológico" |
| 2 | Nunca prometa cura, prazo ou resultado. Nunca "vencer o autismo". **A escuta é da mãe, não do filho** |
| 3 | Nunca use nome, foto ou história de paciente |
| 4 | Nenhum conteúdo é publicado sem passar pelo portão 1 |

A regra 2 tem uma razão que não é só jurídica. O material fala com uma mãe que
está cansada e procurando orientação. Prometer resultado a alguém nessa posição
não é exagero de marketing — é usar a vulnerabilidade de uma pessoa como
argumento de venda. O projeto trata isso como restrição dura, verificada por
teste, e não como recomendação editorial.

---

## Governança de dados e transparência

Este projeto é apresentado como **estudo de caso de escala reduzida** de um
problema que a pesquisa em governança de dados enfrenta em escala grande: como
garantir que um dado que circula é o dado autorizado, que sua proveniência é
conhecida e que sua integridade é demonstrável — quando quem opera o sistema não
é especialista.

| Propriedade | Implementação neste repositório | Correspondente na contabilidade pública |
|---|---|---|
| **Proveniência** | Catálogo com 5 naturezas: fonte, derivado, espelho, atestado, publicado | De onde veio o lançamento |
| **Auditabilidade** | Manifesto `sha256sum -c`, verificável com ferramenta de terceiros | Assinatura e trilha de auditoria |
| **Rastreabilidade** | O build publicado é versionado; `git show` responde "o que estava no ar" | Comparação com exercício anterior |
| **Integridade de dado pessoal** | Política declarativa + linha de base + teste que reprova o delta | LGPD no setor público |
| **Conformidade automatizada** | 4 portões na CI, nenhum com julgamento humano | Ressalva e glosa |

A contribuição deste repositório não é a escala — é que **aqui é possível ver o
mecanismo inteiro**, e observar se ele funciona quando implementado por uma
pessoa, para um caso real, sem equipe de TI.

Análise completa, agenda de pesquisa em cinco perguntas e limites declarados em
[`docs/contexto-de-pesquisa.md`](./docs/contexto-de-pesquisa.md).

---

## Dívidas declaradas

De quinze itens registrados em [`docs/roadmap.md`](./docs/roadmap.md) — um deles,
D-02, resolvido na publicação inicial —, os três mais relevantes ainda abertos:

| ID | Severidade | Dívida |
|---|---|---|
| D-01 | 🔴 Alta | `site/index.html` — a página pública — **não é gerada por script**. É o ativo de maior valor e está fora do pipeline determinístico |
| D-03 | 🟠 Média | O telefone aparece em duas grafias; a do metadado schema.org não tem o nono dígito |
| D-04 | 🟠 Média | A fórmula do ciclo existe em Python e em JavaScript gerado, sem teste que garanta que as duas concordam |

O roadmap também registra os riscos que **não** têm correção agendada e as coisas
que se decidiu **não** fazer — com o motivo. Uma dívida declarada com critério de
aceitação é trabalho agendado; uma dívida não declarada é uma dívida que ninguém
paga.

---

## Contribuir

Contribuições são bem-vindas, especialmente nas dívidas abertas. Antes de abrir
um pull request:

1. Leia [`CONTRIBUTING.md`](./CONTRIBUTING.md) — em especial a seção sobre a
   regra editorial que não pode ser quebrada.
2. Leia os [ADRs](./docs/adr/) se a mudança for estrutural.
3. Rode `make tudo`. A CI executa exatamente o mesmo.

Commits seguem [Conventional Commits](https://www.conventionalcommits.org/).

Para reportar vulnerabilidade ou vazamento de dado pessoal, use o canal privado
descrito em [`SECURITY.md`](./SECURITY.md) — **não** abra issue pública.

---

## Citação

Se este projeto for usado em trabalho acadêmico, cite conforme
[`CITATION.cff`](./CITATION.cff):

```bibtex
@software{kit_instagram_maes_atipicas,
  title  = {Kit Instagram --- Mães Atípicas: pipeline editorial auditável},
  author = {Santos de Melo, Diana},
  year   = {2026},
  url    = {https://dianacard.vercel.app},
  note   = {Governança de dados, linha de base de dados pessoais e
            manifesto de integridade para conteúdo derivado}
}
```

---

## Licença

Licença dupla, por natureza da obra — detalhes em [ADR 0006](./docs/adr/0006-licenca-dupla.md).

| | Alcance | Licença |
|---|---|---|
| **Código** | `.py` na raiz, `scripts/`, `tests/`, `quality/`, `.github/`, configuração | [MIT](./LICENSE-CODE) |
| **Conteúdo** | `Agenda-Diaria.*`, `Kit-*.md`, `Posts-*.txt`, `galeria.html`, `imagens/`, `site/`, `foto-perfil.jpg` | [CC BY-NC-ND 4.0](./LICENSE-CONTENT) |

O **NC** protege o produto comercial da titular. O **ND** protege algo mais
específico: o conteúdo veicula uma afirmação profissional de uma pessoa
identificada. Uma versão modificada, com o nome dela, atribuiria a ela afirmações
que ela não fez — risco profissional real, não formalidade jurídica.

Citação, resumo, comentário e uso educacional com atribuição são permitidos.

---

<div align="center">

**Página pública:** [dianacard.vercel.app](https://dianacard.vercel.app) ·
**Área de trabalho:** [dianacard.vercel.app/trabalho](https://dianacard.vercel.app/trabalho)

<sub>Conteúdo de autoria de Diana Santos de Melo, psicanalista.<br/>
Infraestrutura de engenharia, salvaguardas executáveis e governança de dados<br/>
construídas com o objetivo de que as afirmações deste repositório possam ser verificadas, não acreditadas.</sub>

</div>
