# ADR 0002 — Salvaguardas editoriais como configuração executável e testada

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: necessidade de garantir, de forma verificável, que o
  material nunca viole os limites éticos e legais do serviço

## Contexto

O material se dirige a mães atípicas e é produzido por uma **psicanalista** —
não por uma psicóloga. Essa distinção não é detalhe de vocabulário: o exercício
da psicanálise não exige registro profissional (CRP) e não se confunde com
psicologia clínica. Chamar a autora de "psicóloga", ou o serviço de
"psicoterapia", implicaria atribuição de título e de registro que ela não possui.

Havia, além disso, quatro famílias de risco editorial:

1. **Atribuição de profissão incorreta** — usar "psicóloga", "CRP",
   "psicoterapia", "tratamento psicológico".
2. **Promessa de resultado** — insinuar cura, prazo, garantia, "vencer o autismo".
3. **Escopo do sujeito** — a escuta é da **mãe**. Conteúdo que promete tratar o
   filho está fora do escopo do serviço.
4. **Exposição de terceiro** — nome, foto ou história de paciente.

A abordagem comum a todos esses itens era uma seção de "regras" em Markdown, no
kit. Regra em texto corrido depende de alguém lembrar de lê-la.

## Problema

Escrever as regras em prosa as torna verificáveis apenas por leitura humana, e a
verificação humana é intermitente. O ciclo é de 21 dias, com cinco stories por
dia — mais de cem peças por ciclo. Revisar cada peça contra uma lista mental de
regras não é um processo, é uma esperança.

O problema não é "como documentar as regras", é **como tornar a violação
detectável por máquina**.

## Decisão

As salvaguardas são um arquivo de configuração versionado
([`quality/guardrails.toml`](../../quality/guardrails.toml)) interpretado por um
verificador ([`scripts/verificar_conteudo.py`](../../scripts/verificar_conteudo.py))
e coberto por testes ([`tests/test_guardrails.py`](../../tests/test_guardrails.py)).

A configuração declara atualmente:

| Bloco | Itens | Papel |
|---|---|---|
| `[[proibidos]]` | 12 regras, todas `bloqueante` | Termos e padrões que não podem ocorrer |
| `[negacao]` | 14 marcadores, janela de 2 linhas | Reconhece negação legítima ("não é psicóloga") |
| `[[excecoes]]` | 2 exceções com data e justificativa | Pautas que precisam citar o termo para explicá-lo |
| `[[obrigatorios]]` | 3 termos | O que **precisa** aparecer (ex.: identificação profissional) |

### O ponto central: testar as duas metades

Um verificador que apenas confirma que "o material atual passa" é uma afirmação
fraca. Ele também passa se estiver completamente quebrado — um `return 0`
incondicional passa em qualquer corpus.

Por isso os testes cobrem **os dois lados**:

- **12 violações sintéticas** que *devem* ser detectadas. Se o detector parar de
  funcionar, o teste quebra.
- **7 negações legítimas** que *não podem* ser bloqueadas. Se o detector virar
  um gerador de falsos positivos, o teste quebra.

Sem o primeiro conjunto, o portão é decorativo. Sem o segundo, ele é desligado na
primeira semana por incomodar.

### O ponto mais importante: os testes encontraram defeitos reais

A suíte não foi escrita para confirmar que o código estava certo; ela encontrou
três lacunas que a inspeção manual não havia encontrado:

1. `promessa_de_resultado` não detectava **"resultado garantido"** — o padrão
   assumia a ordem verbo-depois-objeto e não cobria a inversão.
2. `prazo_terapeutico` não detectava **"em 30 dias"** nem **"em um mês"** — o
   padrão exigia uma unidade de tempo específica e não cobria numerais escritos.
3. O marcador de negação reconhecia apenas formas fixas ("não é"), de modo que
   **"não fazemos"** escaparia da atenuação e seria reportado como violação.

Os três foram corrigidos em `quality/guardrails.toml`. Este é o argumento
empírico do projeto: a especificação em prosa estava incompleta, e só a execução
revelou isso.

## Consequências

**Positivas**

- A violação passa a ser um erro de build, não um comentário de revisão.
- As regras ficam legíveis por quem não programa: `guardrails.toml` é TOML, não
  é código.
- As duas exceções têm `aprovado_em` e justificativa, o que impede que se tornem
  permanentes por esquecimento — e há teste que exige que estejam justificadas e
  datadas.
- O mesmo mecanismo é reutilizável: a política de dados pessoais
  ([ADR 0004](0004-governanca-de-dados-como-codigo.md)) segue exatamente o mesmo
  desenho.

**Negativas**

- Falso positivo é o risco permanente. Os dois mecanismos de mitigação são a
  janela de negação e a lista de exceções — ambos exigem manutenção.
- A detecção é lexical, não semântica. Uma promessa de cura escrita com
  eufemismo inédito não é pega. O portão reduz a superfície; a revisão humana
  continua sendo a última linha.
- `escopo` da varredura exclui `docs/`, `scripts/` e `tests/` de propósito,
  porque estes arquivos *precisam* citar os termos proibidos para explicá-los.
  Isso é uma brecha conhecida: um termo proibido escrito em `docs/` não é
  detectado. Está registrado no [`roadmap.md`](../roadmap.md).

## Verificação

```bash
make conteudo            # portão 1 — deve sair com código 0
python -m pytest tests/test_guardrails.py
```

Estado corrente: **0 violações, 72 negações reconhecidas, 2 exceções cobrindo 3 achados**.
