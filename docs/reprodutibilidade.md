# Reprodutibilidade

> **O que este documento é.** O contrato pelo qual qualquer pessoa — a titular,
> um contribuidor, um pesquisador, um auditor — consegue reconstruir exatamente o
> material publicado a partir do código-fonte, e **provar** que o resultado é o
> mesmo. Reprodutibilidade sem prova é promessa.

---

## 1. A afirmação

Este repositório faz uma afirmação específica e verificável:

> Dado o mesmo código-fonte, os mesmos 165 artefatos são produzidos byte a byte,
> com o mesmo hash raiz.

Ela não é uma expectativa. É um teste:

```
tests/test_artefatos.py::test_gerador_de_agenda_e_deterministico
```

O teste executa `gerar_agenda.py` em um diretório temporário e compara o
resultado com os arquivos publicados. Se a geração introduzir qualquer
variabilidade — data de geração no rodapé, ordem de dicionário, separador de
linha dependente do sistema — o teste falha.

### Por que isso importa além da engenharia

A reprodutibilidade é o que transforma "confie em mim" em "verifique". Quando a
titular pergunta se a agenda que ela está lendo é a que foi aprovada, a resposta
não é uma afirmação sobre a integridade de quem respondeu. É:

```bash
python scripts/gerar_manifesto.py --verificar
# hash raiz recalculado == hash raiz registrado → exit 0
```

---

## 2. Requisitos

| Item | Versão mínima | Notas |
|---|---|---|
| Python | 3.11 | `tomllib` na biblioteca padrão; uso de `X \| None` |
| Pillow | 10 | Geração das artes |
| pytest | 8 | Suíte de testes |
| ruff | 0.6 | Análise estática |
| `make` | opcional | No Windows, use `scripts/verificar-tudo.ps1` |
| Git | 2.x | Para o histórico |

Ambiente em que este projeto foi desenvolvido e verificado:

```
Windows 11 · Python 3.14.7 · Pillow 12.3.0 · pytest 9.1.1
```

**O que foi medido e o que foi declarado.** A suíte de testes e os quatro portões
foram executados neste ambiente. As versões 3.11, 3.12 e 3.13 constam da matriz da
CI como versões **declaradas**: serão medidas no primeiro push, e não há
afirmação de resultado anterior a ele. Um número de versão medido em uma máquina
não é um teste de compatibilidade.

As versões declaradas em `pyproject.toml` e nos arquivos de requisitos usam
**faixas de compatibilidade**, não versões exatas. A escolha é deliberada: um
projeto de conteúdo que trava versões exatas envelhece mal, e um pipeline que não
instala daqui a dois anos não é reprodutível — é apenas congelado. A única
dependência obrigatória é Pillow, e a superfície é mantida pequena exatamente
para isso.

---

## 3. Reconstrução em cinco comandos

```bash
git clone <url-do-repositorio>
cd Instagram-Maes-Atipicas

python -m pip install -r requirements-dev.txt

python gerar_agenda.py      # Agenda-Diaria.md + Agenda-Diaria.html
python gerar_imagens.py     # 46 PNGs em imagens/
python preparar_site.py     # 53 arquivos em site/

python scripts/gerar_manifesto.py --verificar   # deve sair com código 0
```

No Windows, sem `make`:

```powershell
python -m pip install -r requirements-dev.txt
powershell -ExecutionPolicy Bypass -File scripts\verificar-tudo.ps1
```

---

## 4. Ordem de geração, e por que ela é obrigatória

```mermaid
graph TD
    K["Kit-*.md<br/>(fonte editorial)"] --> A["gerar_agenda.py"]
    A --> MD["Agenda-Diaria.md"]
    A --> HT["Agenda-Diaria.html"]
    MD --> P["preparar_site.py"]
    I["gerar_imagens.py"] --> PNG["imagens/ 46 PNGs"]
    PNG --> P
    K --> P
    PT["Posts-*.txt"] --> P
    P --> S["site/ 53 arquivos"]
    S --> M["gerar_manifesto.py"]
    MD --> M
    HT --> M
    PNG --> M
    M --> MAN["manifest/artefatos.sha256<br/>+ artefatos.json"]
```

`preparar_site.py` precisa de `Agenda-Diaria.md` e de `imagens/` já gerados. Se
ele rodar antes, copia o estado anterior ou falha. O alvo `make build` cobre a
agenda e o site; `make sitio` cobre as artes. A sequência completa é:

```bash
make sitio && make build
```

O manifesto vem **por último**, sempre. Ele atesta os bytes de tudo; rodar antes
produziria um atestado de um estado que não é o final.

---

## 5. Verificação independente da ferramenta

O manifesto é gerado em dois formatos. O segundo existe para que a verificação
não dependa deste repositório nem de Python:

```bash
# formato padrão do sistema operacional
sha256sum -c manifest/artefatos.sha256
```

```powershell
# equivalente no Windows
Get-Content manifest\artefatos.sha256 | ForEach-Object {
    if ($_ -match '^([0-9a-f]{64})\s+\*?(.+)$') {
        $h = $Matches[1]; $f = $Matches[2]
        if (-not (Test-Path -LiteralPath $f)) { "AUSENTE:    $f"; return }
        $calc = (Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLower()
        if ($calc -ne $h) { "DIVERGENTE: $f" }
    }
}
# saída vazia significa íntegro
```

A escolha do formato `sha256sum -c` foi deliberada. Um formato proprietário
exigiria que quem audita confiasse no código de quem produziu o manifesto — o
oposto de uma prova de integridade. Ver
[ADR 0005](adr/0005-manifesto-de-integridade.md).

### Por que o hash raiz não é citado em documento nenhum

O hash raiz é gravado em [`manifest/artefatos.json`](../manifest/artefatos.json)
— e só ali. `manifest/` é o único diretório excluído da cobertura do próprio
manifesto, por autorreferência. Fora dele, nenhum arquivo versionado cita o hash
raiz nem o total de bytes do conjunto, e isso é deliberado.

A razão é um ponto fixo: o manifesto atesta os bytes de todos os demais
arquivos, inclusive da documentação. Um documento que citasse o hash raiz
invalidaria a si mesmo no instante em que fosse salvo — o hash mudaria por causa
da citação, e a citação ficaria desatualizada. Não é um descuido a evitar com
disciplina: é impossível por construção. Quando é preciso nomear a versão do
conjunto, na mensagem do commit ou na anotação da tag, o valor vem da saída do
script e não é copiado para dentro de arquivo algum.

A exceção é a **contagem de arquivos**, que aparece em prosa em vários
documentos. Ela muda quando alguém adiciona ou remove um arquivo — e nesse
momento a documentação precisa acompanhar. Foi uma escolha: a alternativa, não
citar número algum, deixaria os documentos vagos justamente sobre a única
dimensão que um leitor quer conferir.

---

## 6. O que **não** é determinístico — e está declarado

Honestidade sobre os limites vale mais que a afirmação de perfeição. Estas
propriedades **não** são garantidas:

| Aspecto | Situação | Consequência |
|---|---|---|
| Layout tipográfico das artes | Depende da versão do Pillow e da renderização de fonte | Uma versão maior do Pillow pode alterar pixels sem alterar texto |
| Rasterização de texto | Idem | Nenhuma garantia de pixel-idêntico entre versões maiores |
| Conteúdo de `site/index.html` | **Não é gerado por script** | Não é reconstruível a partir de uma fonte declarativa — a página é ela mesma a fonte |
| Conteúdo de `site/trabalho.html` | Idem | Idem |
| Compatibilidade com a Vercel | Fora do escopo | O deploy não é reproduzível a partir deste repositório |

O primeiro par é o motivo pelo qual o `pyproject.toml` limita `Pillow>=10,<13`:
compatibilidade de layout dentro da mesma faixa maior, sem prometer o impossível
entre versões maiores.

O terceiro item é a dívida técnica de maior prioridade, registrada em
[`roadmap.md`](roadmap.md) e em
[`catalogo-de-artefatos.md`](catalogo-de-artefatos.md#a-dívida-mais-visível).

---

## 7. Verificação de conformidade

Reconstruir os arquivos não basta: é preciso confirmar que eles respeitam as
regras. Os quatro portões fazem isso, e nenhum deles requer julgamento humano para
passar.

```bash
make verificar      # fim de linha → conteúdo → PII → manifesto
make tudo           # lint → testes → verificar
```

| Portão | Comando | Reprova quando |
|---|---|---|
| 0 — Fim de linha | `python scripts/normalizar_eol.py` | Um arquivo de texto está em CRLF |
| 1 — Conteúdo | `python scripts/verificar_conteudo.py` | Uma salvaguarda ética é violada |
| 2 — PII | `python scripts/verificar_pii.py` | Dado pessoal novo ou crítico aparece |
| 3 — Integridade | `python scripts/gerar_manifesto.py --verificar` | Um artefato difere do aprovado |

O portão 0 não é higiene de estilo: um hash calculado sobre bytes só é comparável
entre sistemas operacionais se os bytes forem os mesmos. Sem forma canônica, a
reprovação do portão 3 em um repositório editado no Windows e verificado no Linux
não significaria "o conteúdo mudou". Ver
[ADR 0007](adr/0007-fim-de-linha-canonico.md).

O portão 0 julga o disco; quem julga a **declaração** é
`test_todo_arquivo_de_texto_tem_fim_de_linha_declarado`, que lê o
`.gitattributes` com a precedência do Git e recusa arquivo atestado sem `eol`
explícito. Os dois são necessários: um arquivo em LF agora, mas declarado
`text=auto`, seria reescrito em CRLF no clone de quem usa Windows com o padrão do
Git — e o manifesto, que atesta bytes, deixaria de conferir sem que ninguém
tivesse editado conteúdo.

No Windows, o mesmo conjunto roda em `scripts/verificar-tudo.ps1`, em sete etapas
numeradas: os quatro portões, `ruff check`, `ruff format --check` e `pytest`. A
conferência de formatação está ali de propósito — a CI reprova por formatação, e
um caminho local que a omite produz o pior resultado possível: "passou aqui,
quebrou lá". `-Rapido` pula a suíte para quem está iterando só em texto.

Os scripts `.ps1` são a única exceção à codificação do repositório: eles levam
**BOM UTF-8**, porque o Windows PowerShell 5.1 lê arquivo sem BOM na página de
código ANSI e passa a interpretar acento como delimitador de string. Ver
[ADR 0008](adr/0008-codificacao-de-arquivo.md).

Detalhes completos em [`portoes-de-qualidade.md`](portoes-de-qualidade.md).

---

## 8. Reprodutibilidade da operação diária

O uso cotidiano é reprodutível pela mesma razão que a geração é: a conta do dia
não é uma decisão, é uma função de uma data.

```bash
python scripts/entregar-do-dia.py                     # hoje
python scripts/entregar-do-dia.py --data 2026-10-07   # um dia específico
python scripts/entregar-do-dia.py --dia 21            # pelo número do dia
python scripts/entregar-do-dia.py --sem-link          # só o pacote de texto
python scripts/entregar-do-dia.py --json              # saída para máquina
```

Ancorado em `INICIO = 2026-09-17` e `CICLO = 21`:

```
dia = (dias_desde(INICIO) % 21) + 1        se dias_desde >= 0
dia = None                                  se dias_desde < 0
```

O caso `None` importa: **antes de 17/09/2026 o sistema não devolve dia nenhum**.
Ele não inventa o dia 1 nem o dia 0. Uma data fora do ciclo é uma pergunta cuja
resposta honesta é "o ciclo ainda não começou".

Dez casos de fronteira são verificados por `tests/test_ciclo.py::test_dia_do_ciclo`:

| Data | Dia | Por que este caso |
|---|---|---|
| 16/09/2026 | `None` | Um dia antes do início |
| 17/09/2026 | 1 | Primeiro dia |
| 18/09/2026 | 2 | Dia seguinte |
| 07/10/2026 | 21 | Último dia do ciclo |
| 08/10/2026 | 1 | Reinício |
| 29/10/2026 | 1 | Terceiro dia 1 |
| 17/09/2027 | 9 | Um ano depois — ano bissexto não desloca o ciclo |

---

## 9. Checklist de reprodutibilidade

Para provar que um estado é reprodutível:

- [ ] `python -m pip install -r requirements-dev.txt` sem erro
- [ ] `python scripts/normalizar_eol.py` → **código de saída 0** (a forma canônica veio do clone)
- [ ] `python gerar_agenda.py` → `Agenda-Diaria.md` inalterado no `git diff`
- [ ] `python gerar_imagens.py` → 46 arquivos gerados, nenhum alterado
- [ ] `python preparar_site.py` → 53 arquivos em `site/`, nenhum alterado
- [ ] `python scripts/gerar_manifesto.py --verificar` → **código de saída 0**
- [ ] `python scripts/verificar_conteudo.py` → **código de saída 0**
- [ ] `python scripts/verificar_pii.py` → **código de saída 0**
- [ ] `python -m pytest` → todos os testes passam
- [ ] `python -m ruff check .` → sem avisos
- [ ] `python -m ruff format --check .` → nenhum arquivo a reformatar

O `git diff` vazio depois de regerar é a prova mais forte disponível: significa
que o que está no repositório é exatamente o que o código produz.

---

## 10. Se a reprodutibilidade quebrar

**Antes das três causas abaixo**, verifique qual foi o diagnóstico. O portão 3
separa duas coisas que se parecem e exigem reações opostas: `FIM DE LINHA
DIVERGENTE` é forma de gravação, e resolve com
`python scripts/normalizar_eol.py --aplicar`; `CONTEÚDO ALTERADO` é conteúdo, e
é o que os itens abaixo tratam.

Um `git diff` não-vazio depois de regerar significa uma de três coisas. A ordem
de diagnóstico importa:

1. **Alteração intencional não commitada.** A explicação mais comum. Verifique
   `git status` antes de investigar mais.
2. **Dependência flutuou.** Uma versão nova de Pillow alterou a rasterização.
   Compare com a tabela da seção 6 e verifique `pip list`.
3. **A geração virou não-determinística.** O caso raro e o que importa. Um
   `datetime.now()` esquecido em um template, uma iteração sobre `set`, um
   caminho absoluto vazando para um arquivo de saída. `test_gerador_de_agenda_e_deterministico`
   existe para pegar exatamente isto.

Se for o caso 3, **não regere o manifesto**. O portão 3 está certo ao reprovar, e
regenerar apaga a evidência do defeito.

Há ainda um quarto caso, que não é do conteúdo: **reprovação por erro de parse ou
por texto corrompido em um `.ps1`**. Erro relatado em linha sem defeito visível
pede conferir a codificação do arquivo antes da linha — sem BOM UTF-8, o
PowerShell 5.1 lê acento como delimitador de string e o erro aparece onde a
string termina, não onde ela foi aberta por acidente. A conferência é direta:

```powershell
[System.Management.Automation.Language.Parser]::ParseFile((Resolve-Path scripts\verificar-tudo.ps1).Path, [ref]$null, [ref]$erros)
```

Zero erros é o esperado. Ver [ADR 0008](adr/0008-codificacao-de-arquivo.md).

---

## Leitura relacionada

- [`arquitetura.md`](arquitetura.md) — o pipeline em detalhe
- [`portoes-de-qualidade.md`](portoes-de-qualidade.md) — o que cada portão reprova
- [`catalogo-de-artefatos.md`](catalogo-de-artefatos.md) — o que é fonte e o que é derivado
- [`adr/0005-manifesto-de-integridade.md`](adr/0005-manifesto-de-integridade.md) — a decisão do manifesto
