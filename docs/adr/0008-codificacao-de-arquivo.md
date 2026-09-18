# ADR 0008 — Codificação de arquivo: UTF-8 sem BOM, exceto nos scripts PowerShell

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: como gravar os scripts `.ps1` para que o Windows
  PowerShell 5.1 os leia como o autor escreveu

## Contexto

O [ADR 0007](0007-fim-de-linha-canonico.md) resolveu a forma canônica de fim de
linha. A codificação ficou resolvida por omissão: [`.editorconfig`](../../.editorconfig)
declara `charset = utf-8`, todo arquivo é gravado em UTF-8 e o manifesto atesta
os bytes. Enquanto o critério era "os bytes são os que eu gravei", tudo estava
certo — e o defeito abaixo é exatamente o tipo de coisa que **passa** nesse
critério.

O defeito apareceu ao executar, pela primeira vez, o script que publica o
repositório:

```
powershell -File scripts\publicar-no-github.ps1 -Simular
```

O script não rodou. O parser do PowerShell 5.1 devolveu quatro erros, e três
deles apontavam para linhas que **não tinham defeito algum**:

| Linha | Erro relatado | O que havia na linha |
|---|---|---|
| 205 | `Array index expression is missing or not valid` | uma expressão regular dentro de aspas simples |
| 371 | `The output stream for this command is already redirected` | um `>` literal dentro de uma string |
| 374 | `The output stream for this command is already redirected` | um `Security:` dentro de uma string |
| 385 | `The string is missing the terminator: "` | a última linha do arquivo |

Medido com o leitor real do PowerShell 5.1:

```
[System.Management.Automation.Language.Parser]::ParseInput(
    [IO.File]::ReadAllText($caminho, [Text.Encoding]::GetEncoding(1252)), ...)
```

A causa é uma só, e não é o script: **o Windows PowerShell 5.1 lê arquivo `.ps1`
em UTF-8 *sem BOM* usando a página de código ANSI** (cp1252, no Windows em
português). A sequência UTF-8 de um caractere acentuado é reinterpretada byte a
byte, e alguns desses bytes têm significado para o *tokenizador* da linguagem.
No caso concreto:

| Caractere escrito | Bytes UTF-8 | Como o cp1252 lê | Efeito no parser |
|---|---|---|---|
| `Ó` | `C3 93` | `Ã` + `“` | `“` é **delimitador de string** do PowerShell |
| `—` | `E2 80 94` | `â` + `€` + `”` | `”` é **delimitador de string** do PowerShell |

O `Ó` de `REPOSITÓRIO` abriu uma string que ninguém tinha aberto. O resto do
arquivo foi lido como texto de string, as aspas de verdade ficaram desemparelhadas
e os erros foram aparecendo **cento e oitenta linhas depois** da causa — no `>`
de uma mensagem de ajuda. Diagnóstico por erro relatado era impossível: o erro
apontava para o lugar onde a string finalmente terminou, não para onde ela foi
aberta por acidente.

Experimento controlado, que confirma a causa e a correção:

| Arquivo | Resultado de `'a — b'` |
|---|---|
| UTF-8 **sem** BOM | imprime `a â€” b` (`exit 0`, mas texto corrompido) |
| UTF-8 **com** BOM | imprime `a — b` |

Consequência que interessa para a reprodutibilidade: `scripts/verificar-tudo.ps1`
passava com os mesmos 7 travessões no arquivo, porque **todos eles estão em
comentário** (`#`), fora de qualquer string. O mesmo caractere é inofensivo numa
linha e fatal na linha seguinte. Não há "está tudo bem" que se possa concluir de
um arquivo para outro.

## Decisão

**Todo arquivo de texto é gravado em UTF-8 sem BOM. A exceção é `.ps1`, que leva
BOM UTF-8, porque é a única forma de o Windows PowerShell 5.1 honrar a
codificação declarada.**

1. **Regra.** `.ps1` é gravado em UTF-8 **com** BOM. Todo o resto continua em
   UTF-8 sem BOM.
2. **Declaração.** [`.editorconfig`](../../.editorconfig) declara a exceção
   (`[*.ps1] charset = utf-8-bom`), para que editores que respeitam o arquivo não
   gravem o BOM errado. É a mesma disciplina do ADR 0007: a forma de disco é
   declarada onde a ferramenta lê, e não apenas descrita em documentação.
3. **Garantia.** Dois testes fixam a regra nos dois sentidos:
   `test_scripts_powershell_tem_bom_utf8` (sem BOM, o script mutila a si mesmo no
   parser) e `test_texto_que_nao_e_powershell_nao_tem_bom` (um BOM fora de
   `.ps1` insere um caractere invisível no início do arquivo e desloca a primeira
   linha de tudo que varre texto — inclusive do portão 1, cujas exceções são
   ancoradas com `^`).
4. **Escopo.** A regra vale para `.ps1`. `.psm1` e `.bat`/`.cmd` seguem a mesma
   convenção de fim de linha do ADR 0007, mas não têm BOM declarado: nenhum
   deles existe no repositório, e origem de problema que ainda não existe não
   precisa de regra. Quando o primeiro aparecer, esta decisão é reaberta.
5. **Auditoria.** A distinção entre "erro relatado" e "linha com defeito" entra
   no kit de diagnóstico de [`reprodutibilidade.md`](../reprodutibilidade.md): um
   erro de parse em linha sem defeito visível pede conferir **a codificação do
   arquivo**, não a linha.

## Consequências

**Positivas**

- O script roda no Windows PowerShell 5.1 — a versão instalada por padrão em
  Windows 10 e 11 — sem exigir que a titular instale o PowerShell 7. O caminho de
  publicação é justamente onde a pessoa menos pode tropeçar: se ele falha, a
  hipótese de trabalho é que ela errou, não que o arquivo está mal gravado.
- Os textos em português do script (mensagens de ajuda, nomes de marcador) são
  lidos **e impressos** corretamente, em vez de aparecerem como `Ã“` no console.
- A causa deixa de ser invisível: um BOM tem três bytes, é verificável por teste
  e não depende de o próximo editor ser bem-comportado.

**Negativas**

- O repositório passa a ter **duas** formas de codificação, e quem ler
  [`.editorconfig`](../../.editorconfig) precisa aceitar que a diferença é intencional e está
  declarada no mesmo lugar que a regra. A alternativa era ter uma forma só e um
  script que não roda na versão padrão do Windows — trocar um problema conhecido
  e testado por um problema recorrente e silencioso.
- O BOM altera os bytes do arquivo, e por isso participa do hash do manifesto. É
  o comportamento desejado: o arquivo que roda é o arquivo atestado, e não uma
  versão normalizada dele — a mesma razão pela qual o ADR 0005 recusou atestar
  conteúdo normalizado.
- Ferramenta que grave `.ps1` em UTF-8 sem BOM reintroduz o defeito a cada
  salvamento. A mitigação é o teste da garantia: ele reprova na mesma execução em
  que o defeito aparece, com o nome do arquivo e a razão, em vez de deixar para a
  próxima tentativa de publicação.

## Incidente observado em 2026-09-18

A primeira publicação real do repositório exercitou este ADR de fora para dentro,
e ele reprovou. `scripts/publicar-no-github.ps1` substitui marcadores de
publicação em todo arquivo de texto e, ao fazer isso, gravava cada arquivo com
`UTF8Encoding($false)` — sem BOM. Como o próprio script continha um marcador, ele
reescreveu a si mesmo **e apagou o próprio BOM**, isto é, o estado descrito na
seção "Contexto" acima, o mesmo que impede o Windows PowerShell 5.1 de rodá-lo. O
efeito é silencioso no Linux e no `pwsh`, e visível no portão 7 uma execução
depois: a publicação terminou com sucesso e deixou o repositório vermelho.

Quem acusou foi o teste da garantia, não a inspeção humana — o ponto 3 da decisão
se paga exatamente aqui.

Duas regras saíram do incidente:

1. **Quem reescreve um arquivo decide o BOM pelos bytes originais, não por uma
   constante.** A etapa de substituição lê os três primeiros bytes, verifica se
   são `EF BB BF` e grava com a mesma decisão. Vale para qualquer ferramenta
   futura que edite arquivo em massa: a normalização de fim de linha já fazia
   isso, e era o único passo do fluxo que fazia.
2. **A varredura de marcadores não se inclui.** O script é a *declaração* do que
   se substitui; ele fica de fora por `$PSCommandPath`, e a tabela de marcadores
   fica intacta depois da execução. Sem isso, a primeira execução troca o
   marcador de usuário pelo handle dentro da própria tabela e, a partir daí,
   substitui o handle em vez do marcador — apagando do repositório justamente a
   informação de qual string deveria desaparecer.

O defeito tinha um agravante de teste. `test_marcadores_de_publicacao_estao_dentro_da_lista_conhecida`
tratava o handle e o nome do titular como *marcadores*, e não como o resultado da
substituição; com isso, exigia encontrar o handle dentro do script e **aprovava**
a tabela já corrompida. Um teste que fixa o valor por acidente pode mascarar a
falha que ele deveria pegar — é o oposto do portão que confere a declaração e não
o conteúdo.

`tests/test_metadados.py::test_a_substituicao_de_marcadores_nao_corrompe_o_proprio_script`
lê o texto da etapa de substituição e reprova se qualquer das duas regras for
desfeita. Ele lê em vez de executar porque o cenário é "a primeira publicação
real", que não se repete: montá-lo exigiria um molde, um repositório remoto e a
rede.

## Alternativas descartadas

1. **Reescrever os `.ps1` sem nenhum caractere não-ASCII.** Funciona, e foi a
   primeira direção considerada. Descartada porque (a) trata o sintoma em um
   arquivo e não a classe do defeito — o próximo acento digitado em qualquer
   string reintroduz a falha em silêncio; e (b) custa a qualidade do texto que a
   titular lê em caso de erro, justamente no arquivo que explica o que fazer
   quando algo deu errado.
2. **Publicar sem o script `.ps1`**, deixando os comandos `git` e `gh` em
   documentação. Descartada porque transfere para a pessoa a parte do fluxo que
   tem mais chance de erro (autenticação, substituição de marcadores, ordem dos
   passos) e por isso contraria a razão de o script existir.
3. **Exigir PowerShell 7 (`pwsh`), que lê UTF-8 sem BOM.** Descartada como
   requisito obrigatório: `pwsh` não vem instalado por padrão, e o repositório
   aceita ser publicado da máquina da titular. Quando `pwsh` está presente, o
   script continua funcionando com BOM — a exceção não cria incompatibilidade,
   apenas remove uma dependência de ambiente.
4. **Deixar a codificação implícita, como estava.** É a opção que estava em vigor
   e produziu um script que não executava. Descartada pelo mesmo motivo que o
   ADR 0007 recusou confiar só em `.gitattributes`: o que não é verificado por um
   teste é uma intenção, e intenção não é controle.

## Verificação

- **Execução**: `powershell -ExecutionPolicy Bypass -File scripts\publicar-no-github.ps1 -Simular`
  — `exit 0`, com o resumo dos sete portões e sem alterar nada no disco.
- **Parse**: `[System.Management.Automation.Language.Parser]::ParseFile(...)`
  devolve **zero** erros para os dois scripts `.ps1`.
- **Declaração conferida**: `test_scripts_powershell_tem_bom_utf8` e
  `test_texto_que_nao_e_powershell_nao_tem_bom` (em
  [`tests/test_metadados.py`](../../tests/test_metadados.py)).
- **Integridade**: o manifesto do [ADR 0005](0005-manifesto-de-integridade.md)
  atesta os bytes **com** o BOM, e `sha256sum -c` continua sendo a verificação
  independente.
