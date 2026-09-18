# Portões de qualidade

> **O que este documento é.** A especificação dos quatro portões de conformidade do
> projeto: o que cada um verifica, o que ele reprova, como é executado e como se
> comporta quando falha. Os portões são a razão pela qual este repositório tem
> testes: sem eles, as regras éticas do material seriam prosa.

---

## 1. Por que portões, e não revisão

O material tem um ciclo de 21 dias, com uma legenda, um bloco de hashtags e
cinco stories por dia. São mais de cem peças textuais e 46 artes por ciclo.

Revisar cada peça contra uma lista mental de restrições é possível uma vez.
Repetir isso a cada ciclo, sem falhar, não é. A questão de engenharia não é "como
documentar as regras com clareza", é **como tornar a violação impossível de
passar despercebida**.

Quatro portões fazem isso, cada um cobrindo um tipo de erro diferente:

| Portão | Script | Reprova quando | Caminho |
|---|---|---|---|
| **0 — Fim de linha** | `scripts/normalizar_eol.py` | Um arquivo de texto está gravado em CRLF | [`.gitattributes`](../.gitattributes) |
| **1 — Conteúdo** | `scripts/verificar_conteudo.py` | Uma salvaguarda editorial ou ética é violada | [`quality/guardrails.toml`](../quality/guardrails.toml) |
| **2 — Dados pessoais** | `scripts/verificar_pii.py` | Aparece dado pessoal não inventariado ou dado crítico | [`quality/pii.toml`](../quality/pii.toml) |
| **3 — Integridade** | `scripts/gerar_manifesto.py --verificar` | Um artefato publicado difere do artefato aprovado | [`manifest/`](../manifest) |

O portão 0 tem número zero porque não julga conteúdo: é **pré-condição dos
outros**. Enquanto ele reprova, a reprovação do portão 3 não é interpretável —
bastaria abrir e salvar um documento no Windows para que um hash divergisse sem
que uma única palavra tivesse mudado.

A CI executa os quatro a cada push e a cada pull request
([`.github/workflows/ci.yml`](../.github/workflows/ci.yml)).

---

## 2. Execução

```bash
make verificar      # os quatro portões de conformidade, em sequência
make tudo           # lint + testes + os quatro portões — é o que a CI executa
```

No Windows, sem `make`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\verificar-tudo.ps1
```

O script `verificar-tudo.ps1` executa exatamente os mesmos comandos, na mesma
ordem, e devolve o mesmo código de saída. Não é um caminho alternativo com
semântica própria: é o mesmo pipeline, escrito em PowerShell — incluindo o
`ruff format --check`, porque a CI reprova por formatação e uma verificação local
mais permissiva que a remota não serve para nada.

---

## 3. Portão 0 — Forma canônica de fim de linha

### O que ele verifica

Que todo arquivo de texto esteja gravado em **LF**, e não em CRLF. Parece
preferência de estilo; não é.

O portão 3 atesta que cada artefato publicado é *o mesmo* artefato aprovado,
comparando o SHA-256 dos bytes em disco. Um hash sobre bytes só é comparável
entre máquinas se os bytes forem os mesmos — e o mesmo conteúdo gravado em CRLF
no Windows e em LF no Linux produz **dois hashes diferentes**. Sem forma
canônica, uma reprovação do portão 3 não distinguiria "o conteúdo mudou" de "o
arquivo foi salvo em outro sistema", e o sinal deixaria de ser acionável.

Havia duas saídas: relaxar a atestação, calculando o hash sobre o conteúdo
normalizado; ou exigir uma forma canônica em disco. A primeira foi descartada
porque destrói a única propriedade que torna o manifesto útil — ele é verificável
por `sha256sum -c`, uma ferramenta de terceiro que não conhece regra de
normalização alguma. Uma atestação que só o próprio produtor consegue verificar
não é uma atestação. Ver [ADR 0007](adr/0007-fim-de-linha-canonico.md).

### Como é executado

```bash
python scripts/normalizar_eol.py              # verifica (padrão) — é o que a CI roda
python scripts/normalizar_eol.py --aplicar    # corrige a cópia de trabalho
```

| Código de saída | Significado |
|---|---|
| `0` | Todos os arquivos de texto estão em LF |
| `1` | Há arquivo em CRLF (`--aplicar` corrige) |
| `2` | Erro de configuração |

A verificação e a correção são o mesmo programa, com um sinalizador: o que a CI
roda é exatamente o que o contribuidor roda para consertar. A correção só
reescreve `\r\n`; um `\r` isolado é sinal de arquivo corrompido ou de binário mal
classificado, e reescrevê-lo em silêncio esconderia o problema em vez de
resolvê-lo.

As exceções são declaradas, não decididas caso a caso: `.ps1`, `.psm1`, `.bat` e
`.cmd` ficam em CRLF porque o Windows os exige nessa forma, e arquivos binários
não são tocados. A lista vive em
[`scripts/gerar_manifesto.py`](../scripts/gerar_manifesto.py), junto com a do
manifesto, para que não existam duas verdades sobre o que é texto.

### Estado corrente

`exit 0` — todos os arquivos de texto em LF, e o manifesto comparável entre
Linux e Windows.

---

## 4. Portão 1 — Salvaguardas editoriais e éticas

### O que ele verifica

O arquivo [`quality/guardrails.toml`](../quality/guardrails.toml) declara quatro
blocos de configuração:

| Bloco | Itens | Semântica |
|---|---|---|
| `[[proibidos]]` | **12 regras**, todas `bloqueante` | Padrão que não pode ocorrer no material |
| `[negacao]` | 14 marcadores, janela de 2 linhas | Reconhece negação legítima e não reporta |
| `[[excecoes]]` | 2 entradas, com `aprovado_em` | Pauta que precisa citar o termo para explicá-lo |
| `[[obrigatorios]]` | 3 termos | O que **precisa** estar presente |

### As 12 regras bloqueantes

| `id` | O que ela impede |
|---|---|
| `psicologa` | Atribuição de profissão que a titular não exerce |
| `crp` | Referência a registro profissional que ela não possui |
| `psicoterapia` | Nome de prática que não é a dela |
| `tratamento_psicologico` | Promessa de tratamento, em qualquer forma |
| `terapia_do_filho` | Deslocar a escuta para a criança — a escuta é da mãe |
| `cura` | Qualquer promessa de cura |
| `vencer_autismo` | Enquadrar o autismo como adversário a ser derrotado |
| `promessa_de_resultado` | Garantia, resultado assegurado, promessa de êxito |
| `prazo_terapeutico` | Prazo de resultado: "em 30 dias", "em um mês" |
| `diagnostico_precoce` | Atribuição de competência diagnóstica |
| `antes_e_depois` | Prova visual de transformação, que é promessa de resultado por imagem |
| `exposicao_de_terceiro` | Nome, foto, história ou identificação de paciente |

### Como a negação legítima é preservada

A regra `psicologa` precisa bloquear "Psicóloga Diana" e **não** bloquear
"não sou psicóloga, sou psicanalista" — que é, ele mesmo, um conteúdo correto e
desejável, porque esclarece a diferença entre as profissões.

O mecanismo é uma janela de contexto: o verificador olha a linha e a anterior,
procurando **14 marcadores de negação** dentro de uma janela de 2 linhas. Se
encontrar, o achado é registrado como "negação legítima" e não conta como
violação.

> **Achado real.** Os testes revelaram que os marcadores originais eram formas
> fixas ("não é", "não sou") e que **"não fazemos"** escaparia da atenuação —
> seria reportado como violação. Os marcadores foram reescritos com radicais
> verbais mais `\w*`, cobrindo as conjugações. Ver
> [ADR 0002](adr/0002-salvaguardas-como-codigo.md).

### As 2 exceções, e por que existem

Uma regra bloqueante sem exceção vira uma regra contornada. Duas pautas do
conteúdo precisam **citar** os termos proibidos para explicá-los:

| Exceção | Achados que cobre | Justificativa |
|---|---|---|
| `pauta-diferenca-entre-profissoes` | `psicologa` (pauta nº 7 do kit) | Conteúdo que explica a diferença entre psicanálise e psicologia precisa nomear as duas |
| `pauta-antes-e-depois-da-escuta` | `cura` e `antes_e_depois` (pauta nº 25 do kit) | Pauta que trata da expectativa de transformação precisa nomear o que ela **não** promete |

Uma exceção é casada **por linha**, e por isso pode cobrir mais de uma regra: a
pauta nº 25 nomeia `cura` e "antes e depois" no mesmo título, e as duas menções
são liberadas pelo mesmo registro datado. Duas exceções declaradas cobrem,
portanto, três achados.

Cada exceção carrega `aprovado_em` com data. Há um teste
(`test_toda_excecao_e_justificada_e_datada`) que exige ambos. O motivo é evitar
que uma exceção se torne permanente por esquecimento: ela fica visível, datada e
submetida a revisão.

Há também `test_excecoes_nao_anulam_regras_de_terceiros`, que garante que uma
exceção **não** possa autorizar exposição de terceiro. Exceção tem escopo
declarado.

### Escopo da varredura

```
Agenda-Diaria.md · Kit-Instagram-Psicanalise-Maes-Atipicas.md
Posts-Prontos-Para-Publicar.txt · COMEÇAR-AQUI.txt · galeria.html
gerar_agenda.py · gerar_imagens.py · preparar_site.py · site/index.html
```

Nove arquivos, segundo uma regra única: **entra tudo que é escrito à mão e chega
ao público**. A fonte editorial entra; o gerador que carrega o texto embutido
entra; a página pública escrita à mão entra. Ficam **de fora** duas categorias,
por motivos diferentes:

- `docs/`, `scripts/`, `tests/` (o código de verificação) — **precisam** citar os
  termos proibidos para documentá-los e testá-los. Varrer esses arquivos tornaria
  os portões autocontraditórios.
- o resto de `site/` — é **derivado**. `agenda.html` e `galeria.html` são
  transformações de arquivos já varridos, `kit.md`/`posts.txt` são cópias
  byte-idênticas, e `trabalho.html`/`robots.txt`/`vercel.json` saem de
  `preparar_site.py`, que está no escopo. Varrer o espelho seria redundante; o
  que garante a igualdade é um teste
  (`test_kit_publicado_e_igual_a_fonte`), não o portão de conteúdo.

`site/index.html` está no escopo justamente porque **não** é derivado de nada:
é a única página pública escrita à mão, e era a brecha mais séria da versão
anterior desta política. `galeria.html` foi incluído pelo mesmo motivo: é fonte,
não transformação.

> **Brecha conhecida e declarada.** Um termo proibido escrito em `docs/` não é
> detectado pelo portão. É consequência inevitável de documentar as próprias
> regras, e está registrada em [`roadmap.md`](roadmap.md).

### Códigos de saída

| Código | Constante | Significado |
|---|---|---|
| `0` | `SAIDA_OK` | Nenhuma violação bloqueante |
| `1` | `SAIDA_VIOLACAO` | Há violação bloqueante |
| `2` | `SAIDA_CONFIG` | `guardrails.toml` ausente, inválido ou com regex que não compila |

### Opções

```bash
python scripts/verificar_conteudo.py                  # varre os 9 arquivos do escopo
python scripts/verificar_conteudo.py --verboso        # mostra também as negações reconhecidas
python scripts/verificar_conteudo.py --json           # saída para máquina
python scripts/verificar_conteudo.py --raiz <caminho> # varre outro diretório
```

**Estado corrente: `exit 0` — 0 violações, 72 negações reconhecidas, 3 achados
cobertos por 2 exceções declaradas, 3 termos obrigatórios presentes.**

---

## 5. Portão 2 — Inventário de dados pessoais

### O que ele verifica

Não verifica ausência de dado pessoal — isso é impossível neste projeto e
indesejável, porque é o telefone e o nome que fazem o material servir para
alguma coisa. Verifica **delta**: comparar a fotografia atual do corpus com a
linha de base aprovada em
[`manifest/inventario-pii.json`](../manifest/inventario-pii.json).

A tese está em [`governanca-de-dados.md`](governanca-de-dados.md):

> Dado pessoal **inventariado** é governança. Dado pessoal **desconhecido** é
> incidente.

### Classificação

| Nível | Comportamento |
|---|---|
| `critico` | Reprova **mesmo se estiver na linha de base** — CPF, cartão, credencial, e-mail, data de nascimento, nome de terceiro |
| `inventariado` | Aprovado; reprova **se crescer** |
| ruído | Ignorado, com motivo escrito (`@dataclass`, `@` de sintaxe, versão de dependência) |

### Linha de base corrente

| Categoria | Ocorrências |
|---|---|
| `nome_da_titular` | 67 |
| `link_whatsapp` | 73 |
| `perfil_social` | 26 |
| `telefone_da_titular` | 25 |
| **Total** | **191** em 4 categorias, **0 críticas** |

### Códigos de saída

| Código | Constante | Significado |
|---|---|---|
| `0` | `SAIDA_OK` | Sem dado crítico e sem dado novo |
| `1` | `SAIDA_INCIDENTE` | Dado crítico presente ou dado não inventariado |
| `2` | `SAIDA_CONFIG` | `pii.toml` ausente ou inválido |

### Como atualizar a linha de base

```bash
python scripts/verificar_pii.py --atualizar
```

Este comando **não** é um botão de silenciar. É o momento em que uma pessoa
decide que as ocorrências novas são aceitáveis. A alteração de
`manifest/inventario-pii.json` aparece no diff de um pull request e exige
aprovação de quem é responsável pelo repositório (ver
[`.github/CODEOWNERS`](../.github/CODEOWNERS)).

### Testes associados

`tests/test_governanca_de_dados.py` — 23 testes. O mais importante é
deliberadamente rígido:

```python
def test_inventario_contem_apenas_o_esperado(inventario_pii: dict) -> None:
    encontrados = set(inventario_pii["valores"])
    assert not (encontrados - DADOS_ESPERADOS)
```

Ele falha quando aparece dado pessoal de um **tipo novo** — não porque o dado é
proibido, mas porque é uma decisão que precisa ser tomada por uma pessoa em vez
de absorvida por uma linha de base regerada sem olhar.

Outros invariantes verificados: toda categoria é válida, todo padrão tem motivo
declarado com mais de 40 caracteres, todo ruído é justificado, a base legal é
declarada, e o telefone encontrado é o mesmo número em todas as grafias.

---

## 6. Portão 3 — Integridade dos artefatos

### O que ele verifica

Compara cada arquivo do repositório com o SHA-256 registrado em
[`manifest/artefatos.sha256`](../manifest/artefatos.sha256). Reprova se algo foi
alterado, adicionado ou removido.

### Formatos gerados

| Arquivo | Formato | Uso |
|---|---|---|
| `manifest/artefatos.sha256` | `sha256sum -c` | Verificável com ferramenta do sistema, sem Python |
| `manifest/artefatos.json` | JSON + hash raiz | Identificador do conjunto |

O hash raiz do conjunto fica em `manifest/artefatos.json` — o único diretório
excluído da cobertura, por autorreferência — e **não é citado em nenhum arquivo
atestado**, nem aqui. O motivo é um ponto fixo: como o manifesto atesta os bytes
de todos os demais arquivos, inclusive dos documentos, qualquer literal de
agregado global ficaria obsoleto no instante em que fosse salvo. A versão do
conjunto, quando precisa ser nomeada, vai para a mensagem do commit e para a
anotação da tag. Ver
[`reprodutibilidade.md`, seção 5](reprodutibilidade.md).

### Por que o formato `sha256sum -c`

A escolha foi deliberada. Um formato proprietário exigiria que quem audita
confiasse no código de quem produziu o manifesto — o oposto de uma prova de
integridade. `sha256sum -c` é verificável por qualquer pessoa, em qualquer
sistema, com uma ferramenta que já existe.

### Códigos de saída

| Código | Significado |
|---|---|
| `0` | Manifesto confere |
| `1` | Há divergência (drift) |
| `2` | Manifesto ausente |

### Como reagir a uma reprovação

```
ALTERADO: 3
  Agenda-Diaria.html
  gerar_agenda.py
  quality/guardrails.toml
```

O reflexo correto **não** é regenerar. É ler a lista e confirmar que cada linha
corresponde a uma alteração pretendida. Se corresponder, regenera-se — e o novo
hash raiz passa a constar de `manifest/artefatos.json` e da **mensagem do
commit**. Ele nunca é copiado para um arquivo atestado pelo próprio manifesto,
porque ficaria obsoleto no instante em que fosse salvo.

```bash
python scripts/gerar_manifesto.py           # regera e imprime o novo hash raiz
git diff manifest/                          # revise a diferença antes de commitar
```

Se **não** corresponder, a mensagem do próprio script diz o que fazer:

> Se não foi, o artefato publicado não é o artefato aprovado: investigue antes de
> publicar.

### Determinismo

A reprovação só é informativa porque a geração é determinística, e isso foi
verificado: `test_gerador_de_agenda_e_deterministico` executa `gerar_agenda.py`
em um diretório temporário e compara o resultado byte a byte com os arquivos
publicados. Se a geração fosse não-determinística, nenhuma diferença no manifesto
teria significado.

---

## 7. Ordem de execução, e por que ela importa

```
0. eol         normalizar_eol.py            ← portão 0
1. lint        ruff check + ruff format --check
2. testes      pytest — 5 módulos
3. conteúdo    verificar_conteudo.py      ← portão 1
4. PII         verificar_pii.py           ← portão 2
5. manifesto   gerar_manifesto.py --verificar  ← portão 3
```

O portão 0 vem primeiro porque é a pré-condição dos demais: ele não julga
conteúdo, apenas garante que os bytes em disco são comparáveis entre sistemas.
O manifesto vem por último de propósito: ele atesta os bytes de todos os
arquivos. Se um portão anterior modificar qualquer coisa — desnecessário, mas
possível — o manifesto detectaria, e a falha apareceria na etapa errada. Rodar
por último elimina essa ambiguidade.

---

## 8. Modos de falha conhecidos

Um portão que se pode desligar é um portão que será desligado. Os modos de falha
abaixo estão identificados, e as mitigações são declaradas em vez de presumidas:

| Modo de falha | Risco | Mitigação |
|---|---|---|
| Falso positivo no portão 1 | Alguém adiciona `# noqa` e desliga tudo | 7 casos de negação legítima nos testes; lista de exceções datada |
| Editor reescreve arquivo em CRLF (portão 0) | Divergência de hash sem conteúdo alterado | O script distingue as duas causas e diz "FIM DE LINHA DIVERGENTE", não "CONTEÚDO ALTERADO" |
| `--atualizar` sem revisão no portão 2 | Linha de base cresce silenciosamente | `CODEOWNERS` exige aprovação; o diff é legível |
| Regeração reflexa no portão 3 | O manifesto perde o valor de prova | Procedimento documentado: inspecionar antes de regerar |
| Termo proibido escrito em `docs/` | Não é detectado | Brecha declarada; revisão humana em `docs/` |
| Dado pessoal dentro de imagem | Não é detectado pelo portão 2 | Verificação de EXIF (zero em 46 arquivos) + limite declarado na seção 7 de `governanca-de-dados.md` |
| Detecção lexical não pega eufemismo inédito | Falso negativo | O portão reduz a superfície; a revisão humana continua sendo a última linha |

---

## 9. Fluxo de uma contribuição

```mermaid
graph LR
    A["contribuidor<br/>abre PR"] --> B{"portão 0<br/>fim de linha"}
    B -->|passa| C["CI: lint + testes"]
    B -->|reprova| X["PR bloqueado"]
    C --> D{"portão 1<br/>conteúdo"}
    D -->|passa| E{"portão 2<br/>PII"}
    D -->|reprova| X
    E -->|passa| F{"portão 3<br/>manifesto"}
    E -->|reprova| X
    F -->|passa| G["revisão humana<br/>CODEOWNERS"]
    F -->|reprova| X
    G --> H["merge"]
```

Nenhum portão depende de julgamento humano para passar. A revisão humana vem
**depois**, para julgar o que os portões não conseguem julgar: se a alteração
faz sentido, se a voz está certa, se o material continua sendo da titular.

---

## Leitura relacionada

- [`arquitetura.md`](arquitetura.md) — como os portões se encaixam no pipeline
- [`governanca-de-dados.md`](governanca-de-dados.md) — a política do portão 2
- [`reprodutibilidade.md`](reprodutibilidade.md) — como reproduzir o build
- [`adr/0002-salvaguardas-como-codigo.md`](adr/0002-salvaguardas-como-codigo.md)
- [`adr/0004-governanca-de-dados-como-codigo.md`](adr/0004-governanca-de-dados-como-codigo.md)
- [`adr/0005-manifesto-de-integridade.md`](adr/0005-manifesto-de-integridade.md)
- [`adr/0007-fim-de-linha-canonico.md`](adr/0007-fim-de-linha-canonico.md)
- [`adr/0008-codificacao-de-arquivo.md`](adr/0008-codificacao-de-arquivo.md)
