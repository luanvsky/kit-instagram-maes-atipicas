# ADR 0007 — Forma canônica de fim de linha

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: como conciliar a atestação byte a byte do manifesto
  com um repositório editado no Windows e verificado no Linux

## Contexto

O [ADR 0005](0005-manifesto-de-integridade.md) estabeleceu que o projeto atesta
que cada artefato publicado é *o mesmo* artefato aprovado, comparando o SHA-256
dos bytes em disco. A verificação é feita por `sha256sum -c`, uma ferramenta de
terceiro que não conhece regra alguma deste projeto.

Essa escolha tem uma consequência que só aparece na prática: **um hash sobre
bytes só é comparável se os bytes forem os mesmos**. O mesmo conteúdo, gravado
em CRLF no Windows e em LF no Linux, produz dois hashes diferentes.

O problema deixou de ser hipotético durante a preparação deste repositório. A
medição encontrou **62 arquivos de texto gravados em CRLF** na cópia de trabalho,
enquanto [`.gitattributes`](../../.gitattributes) já declarava LF como forma
canônica. A CI roda em `ubuntu-latest` (LF); o projeto é editado no Windows
(CRLF é o padrão dos editores). A primeira execução da CI teria reprovado o
portão 3 em 62 arquivos — e a reprovação não diria "o conteúdo mudou". Diria
"o conteúdo mudou", que é falso.

Havia, portanto, duas saídas:

| Saída | O que exige | Custo |
|---|---|---|
| **1. Atestação sobre conteúdo normalizado** | O manifesto passaria a ignorar `\r` antes de calcular o hash | A atestação deixa de ser verificável por `sha256sum -c`; passa a exigir o script deste repositório |
| **2. Forma canônica em disco** | Todo texto em LF, com exceções declaradas | Um portão a mais e um script de normalização |

A saída 1 foi **descartada** porque destrói a única propriedade que torna o
manifesto útil. Uma atestação que só o próprio produtor consegue verificar
comprova que o produtor concorda consigo mesmo — não é uma atestação, é uma
convenção. O argumento inteiro de auditabilidade de [`contexto-de-pesquisa.md`](../contexto-de-pesquisa.md)
depende de a verificação ser independente do código que gerou o registro.

## Decisão

**LF é a forma canônica de todo arquivo de texto do repositório, com exceções
declaradas, e a conformidade é verificada por um portão.**

1. **Regra.** Arquivos de texto são gravados em LF, em qualquer sistema
   operacional. As exceções são `.ps1`, `.psm1`, `.bat` e `.cmd`, que o Windows
   exige em CRLF, e os arquivos binários, que não são tocados.
2. **Declaração.** [`.gitattributes`](../../.gitattributes) declara `eol=lf` ou
   `eol=crlf` **explicitamente** por padrão de caminho, incluindo os arquivos
   que não têm extensão (`.gitignore`, `.gitattributes`, `.vercelignore`,
   `.editorconfig`, `CODEOWNERS`, `Makefile`, `LICENSE*`, `*.sha256`). Depender de
   `* text=auto` não bastaria: a conversão de `text=auto` é dependente de
   plataforma, e um arquivo sem extensão não recebe conversão nenhuma.
3. **Garantia.** [`scripts/normalizar_eol.py`](../../scripts/normalizar_eol.py)
   verifica a cópia de trabalho; na CI ele é o **portão 0**. `--aplicar` corrige
   localmente. A exceção de `.ps1` é decidida pela mesma lista de extensões que
   o manifesto usa, para que não existam duas verdades sobre o que é texto.
4. **Diagnóstico.** [`gerar_manifesto.py`](../../scripts/gerar_manifesto.py)
   ganhou `hash_normalizado()`, que devolve o hash do conteúdo na forma canônica
   da extensão. Ele **não** participa da atestação — o manifesto continua
   comparando bytes crus. Ele serve para separar duas causas de divergência que
   exigem reações opostas: "FIM DE LINHA DIVERGENTE" pede normalização;
   "CONTEÚDO ALTERADO" pede investigação.
5. **Consumo.** `.gitattributes` normaliza o que entra e o que sai do Git, mas
   **não** a cópia de trabalho — e é a cópia de trabalho que o manifesto lê, de
   propósito, porque é ela que será publicada. O portão 0 é o que fecha essa
   lacuna, inclusive para arquivos criados fora do Git.

## Consequências

**Positivas**

- Um hash de arquivo passa a ser interpretável: mesma sequência de bytes,
  qualquer que seja o sistema que a produziu. A verificação por `sha256sum -c`
  permanece válida e independente.
- A troca de fim de linha deixa de poluir o histórico do Git com diferenças de
  arquivo inteiro, e o `git diff` continua sendo sinal, não ruído.
- Um colaborador em Linux, macOS ou Windows vê exatamente o mesmo conjunto de
  bytes, o que é a definição operacional de "mesmo artefato".

**Negativas**

- Existe um portão a mais, e ele precisa rodar **primeiro**: enquanto ele
  reprova, a reprovação do portão 3 não é interpretável. Isso está declarado em
  [`portoes-de-qualidade.md`](../portoes-de-qualidade.md), não presumido.
- Editores podem reintroduzir CRLF a cada salvamento. A mitigação é que o script
  de correção é o mesmo que a CI executa, com um sinalizador de diferença:
  ninguém precisa de um procedimento diferente do que a automação usa.
- Arquivos `.ps1` vivem em CRLF e, por isso, têm duas formas legítimas em
  sistemas diferentes. O manifesto atesta a forma de disco, e a mensagem de
  divergência para `.ps1` é a de fim de linha — não a de conteúdo alterado.

## Alternativas descartadas

1. **Atestação sobre conteúdo normalizado** (descrita no Contexto). Destruiria a
   verificabilidade por terceiro, que é a razão de existir do manifesto.
2. **Confiar apenas em `.gitattributes`.** Não cobre arquivo criado fora do Git
   nem arquivo sem extensão, e não é verificado por nenhum portão: seria uma
   declaração sem garantia.
3. **Aceitar as duas formas e documentar a diferença.** Torna o hash não
   comparável entre máquinas, que é exatamente o problema a resolver. Aceitar o
   sintoma não é resolvê-lo.
4. **Converter tudo para LF, inclusive `.ps1`.** CRLF é a convenção do Windows
   para esses arquivos, e as ferramentas da plataforma (PowerShell ISE, editores
   com configuração padrão, o próprio `Set-Content`) os reescrevem em CRLF a
   cada salvamento. O resultado seria divergência perpétua, criada pela
   ferramenta e não pela pessoa. Descartada: transformaria um problema
   resolvido em um problema recorrente.

## Verificação

- **Portão 0**: `python scripts/normalizar_eol.py` — `exit 0` (a CI roda este
  comando; `--aplicar` corrige).
- **Declaração conferida**: o teste `test_a_ci_executa_os_quatro_portoes` prova
  que a CI executa o portão 0; `test_o_caminho_local_cobre_os_mesmos_portoes_que_a_ci`
  e `test_o_makefile_cobre_os_mesmos_portoes_que_a_ci` provam que o atalho de
  Windows e o `Makefile` executam os mesmos quatro. Um portão que existe em um
  lugar e não em outro é documentação, não controle.
- **Diagnóstico conferido**: `test_manifesto_confere_com_os_artefatos` reprova se
  o manifesto não corresponder byte a byte ao que está em disco.
- **Declaração completa conferida**:
  `test_todo_arquivo_de_texto_tem_fim_de_linha_declarado` lê o `.gitattributes`
  com a **mesma precedência do Git** (ganha a última regra que casa, não a mais
  específica) e recusa as duas divergências possíveis — arquivo atestado de texto
  sem `eol` declarado, e bytes no disco diferentes do que foi declarado. O teste
  existe por um achado: `site/.vercelignore` era o único texto atestado que
  herdava `text=auto`, e a divergência apareceu, antes de publicar, como aviso do
  Git de que trocaria LF por CRLF no próximo `checkout`. Um repositório que se
  propõe a ser conferido byte a byte não pode depender de um aviso de rodapé para
  isso.
