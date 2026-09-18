# Arquitetura

> **Resumo em uma frase.** Uma única fonte de verdade declarativa (um ciclo de 21
> dias em Python) é compilada em quatro públicos distintos — a folha de rota da
> titular, 46 artes para redes sociais, um site de duas camadas (vitrine pública
> e área de trabalho privada) e uma página operacional que calcula o dia de hoje
> no navegador — e cada salto entre produção e publicação é vigiado por um portão
> de conformidade executável.

---

## 1. Visão de contexto

Quem usa este sistema não é uma equipe de engenharia. É uma profissional
autônoma que precisa de duas coisas:

1. saber **o que publicar hoje**, sem abrir planilha nem decidir nada;
2. ter as **peças prontas** para publicar — texto e imagem — ao alcance de um
   toque no celular.

Isso define a arquitetura inteira. O sistema não é um CMS: não tem banco de
dados, não tem autenticação, não tem API. É um **compilador de conteúdo** cujo
insumo é um ciclo editorial e cujo produto é um conjunto de arquivos estáticos.

```mermaid
graph TB
    subgraph AUTORA["Autoria"]
        D["Diana Santos de Melo<br/>psicanalista"]
        K["Kit-Instagram-*.md<br/>voz, pautas, regras"]
    end

    subgraph FONTE["Fonte de verdade — Python"]
        G["gerar_agenda.py<br/>INICIO · CICLO=21 · HASHTAGS"]
        C["scripts/ciclo.py<br/>que dia é hoje?"]
        I["gerar_imagens.py<br/>Pillow"]
        S["preparar_site.py<br/>transformação"]
    end

    subgraph PUBLICO["Produto"]
        MD["Agenda-Diaria.md"]
        HT["Agenda-Diaria.html"]
        PNG["imagens/ 46 PNGs"]
        SITE["site/ 53 arquivos"]
    end

    subgraph CONTROLE["Controle"]
        GC["quality/guardrails.toml"]
        GP["quality/pii.toml"]
        V["scripts/verificar_*.py"]
        M["manifest/artefatos.sha256"]
        T["tests/ 5 módulos"]
    end

    D --> K
    K --> G
    G --> MD
    G --> HT
    G --> C
    C --> CLI["scripts/entregar-do-dia.py<br/>pacote + link wa.me"]
    G --> I
    I --> PNG
    MD --> S
    PNG --> S
    S --> SITE
    GC --> V
    GP --> V
    V -.vigia.-> MD
    V -.vigia.-> HT
    V -.vigia.-> SITE
    V -.vigia.-> PNG
    M -.atesta.-> PUBLICO
    T -.exercita.-> FONTE
    T -.exercita.-> V
```

---

## 2. Camadas

### Camada 1 — Fonte de verdade

[`gerar_agenda.py`](../gerar_agenda.py) é o coração. Ele declara:

| Símbolo | Valor | Papel |
|---|---|---|
| `INICIO` | `2026-09-17` | Data que ancora o ciclo |
| `CICLO` | `21` | Dias por ciclo |
| `HASHTAGS` | 3 blocos | Vocabulário de alcance |
| `WA` | `5579998169562` | Número usado em todos os links |
| `build_dias()` | 21 dicionários | Estrutura do ciclo completo |

Importar o módulo é livre de efeitos colaterais. Essa propriedade não é acidental:
é o que permite que `scripts/ciclo.py` importe `INICIO`, `WA`, `build_dias` e
`pacote` **sem duplicar o conteúdo** do ciclo. Duplicar seria a alternativa
fácil e a causa raiz de toda divergência futura.

### Camada 2 — Lógica de ciclo

[`scripts/ciclo.py`](../scripts/ciclo.py) responde a uma pergunta que antes só
existia em JavaScript, dentro do HTML gerado:

```javascript
const dif = Math.round((h - INICIO) / 86400000);
if (dif < 0) return null;
return dif % CICLO + 1;
```

A decisão mais consequente do projeto — *qual é o conteúdo de hoje* — era
inacessível a testes. Não havia como perguntar "e se hoje for 07/10/2026?" sem
abrir um navegador. `ciclo.py` reescreve essa lógica em Python, testável, com
dez casos de fronteira parametrizados:

| Data | Dia do ciclo | Por quê este caso |
|---|---|---|
| 16/09/2026 | `None` | Um dia antes do início: não existe dia 0 |
| 17/09/2026 | 1 | Primeiro dia |
| 07/10/2026 | 21 | Último dia do ciclo |
| 08/10/2026 | 1 | Reinício do ciclo |
| 29/10/2026 | 1 | Terceiro dia 1 |
| 17/09/2027 | 9 | Um ano depois: ano bissexto não desloca o ciclo |

Os dois casos que importam são as pontas: **antes do início** o sistema devolve
`None` em vez de inventar um número — não há dia 0 —, e **no reinício** o ciclo
volta a 1 em vez de 0.

### Camada 3 — Geração de ativos

**Agenda.** `gerar_agenda.py` escreve dois formatos do mesmo modelo de dados:
`Agenda-Diaria.md` (para copiar e colar) e `Agenda-Diaria.html` (com tema
escuro, navegação por dia e um bloco de JavaScript que calcula o dia de hoje no
cliente).

**Artes.** `gerar_imagens.py` produz 46 PNGs com Pillow:

| Formato | Quantidade | Uso |
|---|---|---|
| 1080 × 1350 | 19 | Feed e carrossel |
| 1080 × 1080 | 15 | Feed quadrado |
| 1080 × 1920 | 6 | 5 stories do ciclo + 1 capa de reels |
| várias | 6 | `00-PREVIEW-*` — folhas de contato para inspeção |

As 6 prévias ficam **fora** de `site/imagens/`, que tem 40 arquivos. É uma
decisão: a folha de contato serve para a titular conferir as artes de uma vez, e
não é material de publicação.

**Site.** `preparar_site.py` transforma e copia: injeta tema e `noindex` em
`agenda.html` e `galeria.html`, copia `kit.md` e `posts.txt` byte a byte, copia as
40 imagens, e valida `index.html`.

### Camada 4 — Operação diária

[`scripts/entregar-do-dia.py`](../scripts/entregar-do-dia.py) é o ponto de
contato da usuária. Ele monta o pacote do dia — cabeçalho, título e formato,
arquivos de imagem na ordem de publicação, legenda integral, hashtags, stories —
e o link `wa.me` com o texto codificado.

```bash
python scripts/entregar-do-dia.py                  # hoje
python scripts/entregar-do-dia.py --data 2026-10-07  # data arbitrária
python scripts/entregar-do-dia.py --json             # saída para máquina
```

O link é gerado com `quote(..., safe='')`, o que codifica inclusive `/` e `?`.
Isso é necessário porque o pacote contém URLs de imagem dentro do próprio texto
do link.

---

## 3. Fluxo de dados

```mermaid
sequenceDiagram
    participant K as Kit (voz e pautas)
    participant G as gerar_agenda.py
    participant C as scripts/ciclo.py
    participant E as entregar-do-dia.py
    participant W as WhatsApp

    K->>G: conteúdo editorial
    G->>G: build_dias() → 21 dias
    G->>G: Agenda-Diaria.md + .html
    Note over G: INICIO=17/09/2026, CICLO=21
    C->>G: importa INICIO, WA, build_dias, pacote
    Note over C: (dias % 21) + 1, None antes do início
    E->>C: qual é o dia de hoje?
    C-->>E: dia + data + horário
    E->>G: pacote(dia)
    G-->>E: texto integral
    E->>E: quote(pacote) → link
    E-->>W: cabeçalho + formato + imagens + legenda<br/>+ hashtags + stories + link
```

O ponto arquiteturalmente importante está na seta `C->>G`. `ciclo.py` **não**
redefine os 21 dias: ele importa a estrutura. Existe uma única declaração do
ciclo no projeto, e ela está em `gerar_agenda.py`.

---

## 4. Duas camadas de publicação

| | Vitrine pública | Área de trabalho |
|---|---|---|
| Arquivo | `site/index.html` | `agenda.html`, `galeria.html`, `trabalho.html`, `kit.md`, `posts.txt` |
| Indexação | Permitida — é para ser encontrada | `noindex` + bloqueio em `robots.txt` |
| Gerado por script | **Não** (dívida técnica) | Sim, por `preparar_site.py` |
| Link `wa.me` | 5 | — |
| Público | Mãe que procura o serviço | A titular, no celular |

[`site/robots.txt`](../site/robots.txt) implementa a divisa:

```
User-agent: *
Disallow: /agenda
Disallow: /agenda.html
Disallow: /galeria
Disallow: /galeria.html
Disallow: /trabalho
Disallow: /trabalho.html
Disallow: /kit.md
Disallow: /posts.txt
Allow: /
```

A regra é **o que ajuda a ser encontrada é público; o que ajuda a trabalhar é
privado**. O material da área de trabalho continua acessível por URL direta,
porque a titular precisa dele durante o dia — mas não é oferecido aos buscadores.

> **Dívida registrada.** `site/index.html` é a única página pública e **não é
> gerada** por nenhum script: `preparar_site.py` apenas a valida. Isso significa
> que a página mais importante do ponto de vista de negócio está fora do
> pipeline determinístico. É o item de maior prioridade em
> [`roadmap.md`](roadmap.md).

---

## 5. Mapa do repositório

```
.
├── Agenda-Diaria.md              ← produto principal (folha de rota, 21 dias)
├── Agenda-Diaria.html            ← mesmo conteúdo, navegável, calcula o dia de hoje
├── Kit-Instagram-*.md            ← fonte editorial: voz, pautas, regras, hashtags
├── Posts-Prontos-Para-Publicar.txt
├── COMEÇAR-AQUI.txt              ← porta de entrada da titular
├── galeria.html                  ← folha de contato navegável das 46 artes
├── foto-perfil.jpg
│
├── gerar_agenda.py               ← GERADOR 1 · raiz: interface da titular
├── gerar_imagens.py              ← GERADOR 2
├── preparar_site.py              ← GERADOR 3
│
├── scripts/                      ← ferramentas de engenharia
│   ├── ciclo.py                  ← fonte única da lógica de ciclo em Python
│   ├── entregar-do-dia.py        ← pacote do dia + link wa.me
│   ├── normalizar_eol.py         ← PORTÃO 0
│   ├── verificar_conteudo.py     ← PORTÃO 1
│   ├── verificar_pii.py          ← PORTÃO 2
│   ├── gerar_manifesto.py        ← PORTÃO 3
│   ├── verificar-tudo.ps1        ← os quatro portões + lint + testes no Windows
│   └── publicar-no-github.ps1    ← publicação inicial, em um comando
│
├── quality/                      ← políticas executáveis
│   ├── guardrails.toml           ← 12 regras éticas bloqueantes
│   └── pii.toml                  ← 11 padrões de dado pessoal
│
├── tests/                        ← 5 módulos de teste + conftest, ver contrato abaixo
├── manifest/                     ← prova de integridade + linha de base de PII
├── docs/                         ← arquitetura, governança, 7 ADRs, roadmap
├── imagens/                      ← 46 PNGs publicados ou de inspeção
├── site/                         ← build publicado (53 arquivos)
└── .github/                      ← CI (6 jobs), templates de issue e PR, dependabot, CODEOWNERS
```

---

## 6. Contrato de teste

Cinco módulos de teste e um `conftest.py` com 9 fixtures compartilhadas. Cada um
cobre um eixo diferente de risco. A separação não é por arquivo testado — é por
**que tipo de erro cada eixo deixa passar**.

| Módulo | Eixo | Pergunta que responde |
|---|---|---|
| [`test_ciclo.py`](../tests/test_ciclo.py) | Aritmética temporal | A conta do dia está certa nas fronteiras? |
| [`test_guardrails.py`](../tests/test_guardrails.py) | Ética e regulação | A violação é detectada *e* a negação legítima passa? |
| [`test_artefatos.py`](../tests/test_artefatos.py) | Integridade | O publicado é o aprovado, byte a byte? |
| [`test_governanca_de_dados.py`](../tests/test_governanca_de_dados.py) | Dados pessoais | Nada novo entrou sem decisão? |
| [`test_metadados.py`](../tests/test_metadados.py) | Coerência das declarações | O que os arquivos dizem uns sobre os outros continua verdadeiro? |

### A filosofia por trás do módulo de guardrails

Um teste que afirma "o material atual passa pelos guardrails" é uma afirmação
**fraca**, porque ela também é verdadeira se o verificador estiver quebrado. Um
`return 0` incondicional passaria.

Por isso `test_guardrails.py` exercita as duas metades do portão:

- **12 violações sintéticas** que *devem* ser detectadas;
- **7 negações legítimas** que *não podem* ser bloqueadas.

Sem o primeiro grupo, o portão é decorativo — uma cerimônia que não olha nada.
Sem o segundo, ele é desligado na primeira semana por incomodar quem escreve.

**E os testes justificaram o investimento.** Eles encontraram três lacunas reais
que a inspeção manual não havia encontrado: `promessa_de_resultado` não pegava
"resultado garantido" (ordem invertida), `prazo_terapeutico` não pegava "em 30
dias" nem "em um mês" (numerais escritos), e o marcador de negação reconhecia
apenas formas fixas — de modo que "não fazemos" escaparia da atenuação. Os três
foram corrigidos. Ver
[ADR 0002](adr/0002-salvaguardas-como-codigo.md), que documenta a decisão.

### O módulo de governança tem uma asserção deliberadamente rígida

```python
def test_inventario_contem_apenas_o_esperado(inventario_pii: dict) -> None:
    encontrados = set(inventario_pii["valores"])
    assert not (encontrados - DADOS_ESPERADOS)
```

O conjunto de categorias de dado pessoal é **fechado**. Este teste falha não
quando aparece dado **proibido**, mas quando aparece dado **de um tipo novo** —
porque dado pessoal de tipo novo é uma decisão que precisa ser tomada por uma
pessoa, não absorvida por uma linha de base regerada. É a tradução em código da
tese:

> Dado pessoal **inventariado** é governança. Dado pessoal **desconhecido** é
> incidente.

---

## 7. Decisões estruturais

| Decisão | Registro |
|---|---|
| Geradores ficam na raiz, não em `src/` | [ADR 0001](adr/0001-geradores-na-raiz.md) |
| Salvaguardas éticas são configuração executável e testada | [ADR 0002](adr/0002-salvaguardas-como-codigo.md) |
| `site/` é versionado; `site/.vercel/` não | [ADR 0003](adr/0003-versionar-o-build-do-site.md) |
| Dados pessoais governados por linha de base + delta | [ADR 0004](adr/0004-governanca-de-dados-como-codigo.md) |
| Integridade atestada por manifesto SHA-256 | [ADR 0005](adr/0005-manifesto-de-integridade.md) |
| Licença dupla: MIT no código, CC BY-NC-ND no conteúdo | [ADR 0006](adr/0006-licenca-dupla.md) |
| Fim de linha canônico (LF), com portão próprio | [ADR 0007](adr/0007-fim-de-linha-canonico.md) |
| UTF-8 sem BOM, exceto `.ps1`, que exige BOM | [ADR 0008](adr/0008-codificacao-de-arquivo.md) |

---

## 8. Propriedades estruturais garantidas

Estas não são intenções. São propriedades verificadas por teste, a cada execução
da CI:

| Propriedade | Como é garantida |
|---|---|
| Uma única declaração do ciclo | `ciclo.py` importa de `gerar_agenda.py`; não redefine |
| Geração determinística | `test_gerador_de_agenda_e_deterministico` — regera em diretório temporário e compara |
| Nenhum EXIF nas artes | `test_pngs_sao_rgb_e_sem_metadados_de_camera` — 46 arquivos, zero metadados |
| Fontes e espelhos coincidem | `test_kit_publicado_e_igual_a_fonte` e `test_posts_publicados_sao_iguais_a_fonte` |
| O publicado é o aprovado | `test_manifesto_confere_com_os_artefatos` |
| Zero dado pessoal crítico | `test_inventario_nao_tem_dado_critico` |
| Nenhum segredo versionado | `test_nenhum_arquivo_de_segredo_versionado` |
| A área de trabalho não é indexável | `test_robots_bloqueia_area_de_trabalho` |
| Fim de linha canônico em todo texto | `python scripts/normalizar_eol.py` — portão 0 |
| Os quatro portões rodam nos três caminhos | `test_a_ci_executa_os_quatro_portoes`, `test_o_makefile_cobre_os_mesmos_portoes_que_a_ci`, `test_o_caminho_local_cobre_os_mesmos_portoes_que_a_ci` |

Estas são as afirmações que alguém pode fazer sobre este repositório sem
precisar acreditar em ninguém.

---

## Leitura relacionada

- [`portoes-de-qualidade.md`](portoes-de-qualidade.md) — o que cada portão reprova
- [`catalogo-de-artefatos.md`](catalogo-de-artefatos.md) — inventário arquivo a arquivo
- [`reprodutibilidade.md`](reprodutibilidade.md) — como reproduzir o build
- [`governanca-de-dados.md`](governanca-de-dados.md) — dados pessoais
- [`contexto-de-pesquisa.md`](contexto-de-pesquisa.md) — a ponte com a pesquisa
- [`roadmap.md`](roadmap.md) — dívidas conhecidas
