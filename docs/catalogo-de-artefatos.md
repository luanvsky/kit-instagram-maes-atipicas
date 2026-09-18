# Catálogo de artefatos

> **O que este documento é.** O inventário declarado do repositório — cada
> arquivo, sua natureza, quem o gera, quem pode editá-lo à mão e o que acontece
> se ele mudar. Existe porque uma pergunta aparece toda vez que alguém novo
> contribui: **"posso editar este arquivo?"**. A resposta não deveria depender de
> adivinhação.

---

## 1. Como ler a coluna "editável"

| Marca | Significado | Se você editar à mão |
|---|---|---|
| **fonte** | Escrito por pessoa. É a verdade. | O correto. |
| **derivado** | Gerado por script a partir de uma fonte. | A edição **será apagada** na próxima geração, e o portão 3 vai reprovar antes disso |
| **espelho** | Cópia byte-idêntica de outro arquivo. | Idem — a cópia é refeita por `preparar_site.py` |
| **atestado** | Registro de integridade ou de decisão. | Só por meio do script que o gera, com revisão |
| **publicado** | O que está no ar. | Altera produção. Exige decisão. |

### Sobre o que este catálogo não mede

As tabelas listam **natureza, origem e função** — nunca tamanho, contagem de
linhas ou número de testes por arquivo. Números medidos envelhecem a cada edição
e transformariam este documento em um relatório desatualizado, que alguém
precisa corrigir à mão. O tamanho de cada arquivo está em
[`manifest/artefatos.json`](../manifest/artefatos.json), que é gerado e por isso
não pode divergir; os literais que aparecem em prosa são apenas os que resistem a
uma edição típica — como a contagem de arquivos do conjunto.

---

## 2. Conteúdo — o produto

| Arquivo | Natureza | Gerado por | Notas |
| --- | --- | --- | --- |
| [`Agenda-Diaria.md`](../Agenda-Diaria.md) | derivado | `gerar_agenda.py` | Folha de rota dos 21 dias. Formato de cópia e colagem |
| [`Agenda-Diaria.html`](../Agenda-Diaria.html) | derivado | `gerar_agenda.py` | Mesmo modelo, navegável. O dia de hoje é calculado no cliente |
| [`Kit-Instagram-Psicanalise-Maes-Atipicas.md`](../Kit-Instagram-Psicanalise-Maes-Atipicas.md) | **fonte** | — | Voz, pautas, regras de linguagem, hashtags, valor da sessão. **O documento mais importante do projeto** |
| [`Posts-Prontos-Para-Publicar.txt`](../Posts-Prontos-Para-Publicar.txt) | **fonte** | — | Legendas em formato bruto para publicação |
| [`COMEÇAR-AQUI.txt`](../COMEÇAR-AQUI.txt) | **fonte** | — | Porta de entrada da titular: o que ler, em que ordem |
| [`galeria.html`](../galeria.html) | **fonte** | — | Folha de contato navegável das 46 artes |
| [`foto-perfil.jpg`](../foto-perfil.jpg) | **fonte** | — | Imagem de perfil para redes |

### Sobre a natureza dupla da agenda

`Agenda-Diaria.md` e `Agenda-Diaria.html` são **derivados**, mas não são
descartáveis. Eles são versionados porque são o produto entregue à titular — o
arquivo que ela abre no celular, não um subproduto interno. Versioná-los é o que
permite responder "o que estava publicado em 03/10/2026?" com um `git show`.

Isso cria uma obrigação: **quem edita `Agenda-Diaria.md` à mão está criando uma
divergência que será apagada**. A alteração correta é sempre em
`gerar_agenda.py`, seguida de `make build`.

---

## 3. Código — os geradores

Ficam na raiz por decisão registrada em [ADR 0001](adr/0001-geradores-na-raiz.md):
são a interface da titular, não um pacote distribuível.

| Arquivo | Papel |
| --- | --- |
| [`gerar_agenda.py`](../gerar_agenda.py) | Fonte de verdade do ciclo: `INICIO`, `CICLO`, `HASHTAGS`, `build_dias()`, `pacote()`. Escreve o `.md` e o `.html` |
| [`gerar_imagens.py`](../gerar_imagens.py) | Gera as 46 artes com Pillow. `PHONE` na linha 30 |
| [`preparar_site.py`](../preparar_site.py) | Transforma e copia para `site/`; injeta tema e `noindex`; valida `index.html` |

### Contrato de importação

Importar `gerar_agenda` é livre de efeitos colaterais — nada é escrito, nada é
lido do disco além do próprio módulo. Essa propriedade é **necessária**: é o que
permite que `scripts/ciclo.py` importe a estrutura do ciclo sem duplicá-la.

Se uma contribuição futura adicionar trabalho no nível do módulo, ela quebra
`scripts/ciclo.py`, `scripts/entregar-do-dia.py` e cinco módulos de teste de uma
vez. Está registrado aqui porque é a armadilha mais fácil de cair.

---

## 4. Código — as ferramentas

| Arquivo | Papel |
| --- | --- |
| [`scripts/ciclo.py`](../scripts/ciclo.py) | Fonte única da lógica de "que dia é hoje" em Python. Importa de `gerar_agenda` |
| [`scripts/entregar-do-dia.py`](../scripts/entregar-do-dia.py) | Monta o pacote do dia e o link `wa.me` |
| [`scripts/normalizar_eol.py`](../scripts/normalizar_eol.py) | **Portão 0** — forma canônica de fim de linha. Importa as listas de extensão de `gerar_manifesto.py` para não haver duas verdades sobre o que é texto |
| [`scripts/verificar_conteudo.py`](../scripts/verificar_conteudo.py) | **Portão 1** — salvaguardas editoriais e éticas |
| [`scripts/verificar_pii.py`](../scripts/verificar_pii.py) | **Portão 2** — inventário de dados pessoais |
| [`scripts/gerar_manifesto.py`](../scripts/gerar_manifesto.py) | **Portão 3** — integridade SHA-256 |
| [`scripts/verificar-tudo.ps1`](../scripts/verificar-tudo.ps1) | Executa os quatro portões, a análise estática (com formatação) e os testes no Windows, sem `make` |
| [`scripts/publicar-no-github.ps1`](../scripts/publicar-no-github.ps1) | Publicação inicial do repositório, em um comando |

### A duplicação que existe de propósito — e a que não existe

`gera_agenda.py` escreve JavaScript que calcula o dia de hoje no navegador; e
`scripts/ciclo.py` faz a mesma conta em Python. **São duas implementações da
mesma regra**, e isso normalmente é um defeito.

Aqui é uma decisão: o HTML precisa da conta no cliente, porque a página fica
aberta por dias e o dia precisa avançar sozinho; o CLI precisa da conta em
Python, porque testes não rodam JavaScript. O que se evita é duplicar o
**conteúdo**: os 21 dias, as hashtags, o telefone e as regras vivem em um lugar
só, e `ciclo.py` importa de `gerar_agenda.py`.

A regra de manutenção é: **se a fórmula do ciclo mudar, os dois mudam na mesma
contribuição**. `test_dia_do_ciclo` cobre dez casos de fronteira para detectar o
esquecimento.

---

## 5. Políticas — regras executáveis

| Arquivo | Papel |
| --- | --- |
| [`quality/guardrails.toml`](../quality/guardrails.toml) | 12 regras bloqueantes, 14 marcadores de negação (janela simétrica de 2 linhas), 2 exceções datadas, 3 termos obrigatórios |
| [`quality/pii.toml`](../quality/pii.toml) | 11 padrões de dado pessoal (6 críticos + 5 inventariados), 5 entradas de ruído declaradas, base legal |

Estes dois arquivos são a razão de existir da maior parte da engenharia deste
repositório. São TOML — não código — porque precisam ser editáveis por quem
entende do assunto, não só por quem entende de Python. Ver
[ADR 0002](adr/0002-salvaguardas-como-codigo.md) e
[ADR 0004](adr/0004-governanca-de-dados-como-codigo.md).

---

## 6. Artefatos de atestação

| Arquivo | Natureza | Gerado por | Contém |
| --- | --- | --- | --- |
| [`manifest/artefatos.sha256`](../manifest/artefatos.sha256) | atestado | `gerar_manifesto.py` | 165 linhas no formato `sha256sum -c` |
| [`manifest/artefatos.json`](../manifest/artefatos.json) | atestado | `gerar_manifesto.py` | Mesmo conteúdo, em JSON, + hash raiz do conjunto |
| [`manifest/inventario-pii.json`](../manifest/inventario-pii.json) | atestado | `verificar_pii.py --atualizar` | Linha de base: 191 ocorrências, 4 categorias |

Estes arquivos **não são relatórios**. São **registros de decisão**: um pull
request que os altera está declarando "estas mudanças são conhecidas e
aceitas", e é por isso que `CODEOWNERS` exige aprovação específica para eles.

A regra prática: se o portão 3 reprovou e você não sabe explicar cada linha da
diferença, **não regere o manifesto**. A reprovação está certa.

---

## 7. Testes

| Arquivo | Eixo |
| --- | --- |
| [`tests/conftest.py`](../tests/conftest.py) | 9 fixtures compartilhadas |
| [`tests/test_ciclo.py`](../tests/test_ciclo.py) | Aritmética temporal e fronteiras |
| [`tests/test_guardrails.py`](../tests/test_guardrails.py) | Violação detectada **e** negação legítima preservada |
| [`tests/test_artefatos.py`](../tests/test_artefatos.py) | Integridade: o publicado é o aprovado |
| [`tests/test_governanca_de_dados.py`](../tests/test_governanca_de_dados.py) | Dados pessoais: nada novo sem decisão |
| [`tests/test_metadados.py`](../tests/test_metadados.py) | Coerência entre declarações: versão, citação, marcadores de publicação e cobertura dos portões nos três runners |

A divisão não é por arquivo testado — é por **tipo de erro que cada eixo deixa
passar**. Os nomes dos testes são as asserções que este repositório faz sobre si
mesmo, e estão catalogadas em
[`arquitetura.md`, seção 8](arquitetura.md).

---

## 8. Site — o que está publicado

`site/` tem 53 arquivos (13 na raiz, 40 em `site/imagens/`), mais dois de estado
local ignorados.

| Arquivo | Indexável | Gerado por | Papel |
| --- | --- | --- | --- |
| `site/index.html` | **Sim** | — (**dívida**) | Vitrine pública do serviço. 5 links `wa.me` |
| `site/agenda.html` | Não | `preparar_site.py` | Agenda com tema escuro e `noindex`. Preserva os 21 dias |
| `site/galeria.html` | Não | `preparar_site.py` | Galeria com tema e `noindex` |
| `site/trabalho.html` | Não | — | Área de trabalho da titular |
| `site/kit.md` | Não | cópia | **Espelho byte-idêntico** do kit |
| `site/posts.txt` | Não | cópia | **Espelho byte-idêntico** dos posts |
| `site/imagens/` | Não | cópia | As artes publicadas (prévias excluídas) |
| `site/robots.txt` | — | — | Bloqueia `/agenda`, `/galeria`, `/trabalho`, `/kit.md`, `/posts.txt` |
| `site/vercel.json` | — | — | Configuração de deploy |
| `site/favicon.png` · `site/og.png` | — | — | Ícone e imagem de compartilhamento |
| `site/foto-perfil.jpg` | — | cópia | Foto do perfil na página pública |
| `site/.vercelignore` | — | — | **Versionado** — configuração legítima |
| `site/.gitignore` | — | — | Ignora estado da Vercel |
| `site/.vercel/` | — | CLI da Vercel | **Não versionado** — contém `projectId` e `orgId` |

### A dívida mais visível

`site/index.html` é a única página pública e **não é gerada por script**:
`preparar_site.py` apenas a valida. É a página mais importante do ponto de vista
de negócio e está fora do pipeline determinístico. Consequência concreta: seu
conteúdo não aparece em `Agenda-Diaria.md` nem no ciclo, e uma alteração nela não
é rastreável até uma fonte declarativa. É o item de prioridade máxima em
[`roadmap.md`](roadmap.md).

---

## 9. Documentação

| Arquivo | Conteúdo |
| --- | --- |
| [`README.md`](../README.md) | Porta de entrada técnica |
| [`docs/arquitetura.md`](arquitetura.md) | Camadas, fluxo de dados, contrato de teste |
| [`docs/governanca-de-dados.md`](governanca-de-dados.md) | Dados pessoais: base legal, inventário, retenção |
| [`docs/portoes-de-qualidade.md`](portoes-de-qualidade.md) | Os quatro portões em detalhe |
| [`docs/catalogo-de-artefatos.md`](catalogo-de-artefatos.md) | Este documento |
| [`docs/reprodutibilidade.md`](reprodutibilidade.md) | Como reconstruir o resultado |
| [`docs/contexto-de-pesquisa.md`](contexto-de-pesquisa.md) | Ponte com governança de dados e transparência |
| [`docs/roadmap.md`](roadmap.md) | Dívidas, riscos e direção |
| [`docs/adr/`](adr/) | 8 arquivos — registros de decisão de arquitetura |

---

## 10. Artefatos de comunidade

| Arquivo | Papel |
|---|---|
| [`CONTRIBUTING.md`](../CONTRIBUTING.md) | Como contribuir; a regra editorial que não pode ser quebrada |
| [`SECURITY.md`](../SECURITY.md) | Como reportar vulnerabilidade e vazamento de dado |
| [`GOVERNANCE.md`](../GOVERNANCE.md) | Quem decide o quê |
| [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md) | Conduta esperada |
| [`CHANGELOG.md`](../CHANGELOG.md) | Histórico versionado |
| [`CITATION.cff`](../CITATION.cff) | Como citar em trabalho acadêmico |
| [`LICENSE`](../LICENSE) · [`LICENSE-CODE`](../LICENSE-CODE) · [`LICENSE-CONTENT`](../LICENSE-CONTENT) | Licença dupla — [ADR 0006](adr/0006-licenca-dupla.md) |
| [`.github/`](../.github) | CI, templates de issue e PR, dependabot, CODEOWNERS |

---

## Leitura relacionada

- [`arquitetura.md`](arquitetura.md) — por que a estrutura é esta
- [`reprodutibilidade.md`](reprodutibilidade.md) — como reconstruir cada artefato
- [`roadmap.md`](roadmap.md) — o que muda a seguir
