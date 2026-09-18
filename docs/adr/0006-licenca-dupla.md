# ADR 0006 — Licença dupla: código e conteúdo

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: sob quais termos o material pode ser usado por
  terceiros

## Contexto

O repositório contém duas categorias de obra com regimes jurídicos diferentes:

| Categoria | Exemplos | Natureza |
|---|---|---|
| **Código** | 3 geradores, 6 scripts em `scripts/`, 4 módulos de teste, políticas TOML | Ferramenta de software |
| **Conteúdo** | `Agenda-Diaria.md`, `Kit-*.md`, `Posts-*.txt`, 46 artes, `site/index.html` | Obra autoral de terceiro |

O código foi escrito para produzir o conteúdo. O conteúdo é escrito pela titular
do serviço — é trabalho dela, com valor comercial direto.

Aplicar uma licença única erraria nos dois lados:

- **MIT para tudo** permitiria que alguém copiasse o material da titular, o
  perfil do Instagram e o texto da agenda, e publicasse como seu próprio serviço.
  Isso não é hipotético: um kit de 21 dias pronto para copiar é justamente o
  ativo comercial em questão.
- **CC BY-NC-ND para tudo** impediria que alguém reutilizasse os scripts — o que
  é inofensivo e desejável, porque o código não tem valor comercial isolado e
  melhorias nele beneficiam a titular.

## Decisão

Licença dupla, com escopo declarado e sem ambiguidade:

| Licença | Arquivo | Alcance |
|---|---|---|
| **MIT** | [`LICENSE-CODE`](../../LICENSE-CODE) | Todo o código-fonte, as políticas em `quality/`, a configuração e os testes |
| **CC BY-NC-ND 4.0** | [`LICENSE-CONTENT`](../../LICENSE-CONTENT) | Os documentos de conteúdo, as artes em `imagens/`, o build publicado em `site/` e a identidade visual |
| — | [`LICENSE`](../../LICENSE) | Mapa de qual licença se aplica a qual caminho |

### O escopo é por caminho, não por tipo de arquivo

A divisa não é "`.py` versus `.md`". É por **pasta**:

```
MIT          →  *.py na raiz, scripts/, tests/, quality/, .github/, configuração
CC BY-NC-ND  →  Agenda-Diaria.{md,html}, Kit-*.md, Posts-*.txt,
                COMEÇAR-AQUI.txt, galeria.html, imagens/, site/, foto-perfil.jpg
```

A razão de ser por caminho é que a fronteira precisa ser decidível por qualquer
pessoa, sem julgamento. "É código?" é uma pergunta interpretativa. "Está em
`scripts/`?" não é.

### Por que NC-ND para o conteúdo

- **NC (NonCommercial)** — o conteúdo é o produto comercial da titular. Uso
  comercial por terceiros sem autorização é exatamente o cenário a evitar.
- **ND (NoDerivatives)** — o conteúdo veicula uma **afirmação profissional
  específica**, feita por uma pessoa identificada e habilitada. Uma versão
  modificada, ainda com o nome dela, atribuiria a ela afirmações que ela não fez.
  Esse é um risco profissional real, não uma formalidade jurídica.

ND não impede citação, resumo, comentário, crítica ou uso educacional com
atribuição — o que o próprio texto da CC BY-NC-ND 4.0 estabelece.

### Por que MIT para o código

O código não é o ativo. É a ferramenta. Permitir reuso, modificação e até uso
comercial do **código** reduz o atrito para contribuição e não ameaça nada. A
permissividade é uma vantagem aqui, não um risco.

## Consequências

**Positivas**

- Fica explícito, por escrito, o que pode e o que não pode — que é o principal
  efeito prático de uma licença.
- A contribuição de código é juridicamente simples: MIT com o `Co-authored-by`
  do Git já resolve atribuição.
- A titular mantém controle sobre sua obra autoral mesmo que o código seja
  amplamente reutilizado.

**Negativas**

- Dois textos de licença aumentam a fricção de leitura. Mitigado pelo `LICENSE`
  raiz, que é um mapa, e por uma seção do `README`.
- **A atribuição do código depende do passo de publicação**: o texto da licença
  entra no repositório com o titular preenchido, e quem preenche é o parâmetro
  `-Titular` de
  [`scripts/publicar-no-github.ps1`](../../scripts/publicar-no-github.ps1). A
  publicação inicial já gravou `Copyright (c) 2026 Victor de Melo` em
  [`LICENSE-CODE`](../../LICENSE-CODE) e o mesmo nome em `CITATION.cff`, mas, em
  um molde ainda não publicado, a licença do código é inválida até esse passo
  rodar. A dívida D-02, que era esse marcador em aberto, está resolvida em
  [`roadmap.md`](../roadmap.md).
- O conteúdo CC BY-NC-ND está no mesmo repositório do código MIT, o que exige
  que quem redistribui o repositório inteiro leia o `LICENSE`. Inevitável, dado
  que as duas categorias se referenciam mutuamente.

## Alternativas descartadas

1. **MIT para tudo.** Permitiria apropriação comercial do material autoral.
   Descartada.
2. **CC BY-NC-ND para tudo.** Impediria reuso do código sem ganho
   correspondente. Descartada por desproporção.
3. **Todos os direitos reservados.** Fecharia a porta para contribuições, que é
   o objetivo explícito de publicar no GitHub. Descartada.
4. **Separar em dois repositórios.** Aumentaria a complexidade operacional e
   quebraria o manifesto de integridade único, que é a garantia de que o
   conteúdo publicado corresponde ao código que o gera.

## Verificação

Não há portão automático para licença. A conformidade depende de revisão humana
no momento da contribuição. O `CONTRIBUTING.md` declara que toda contribuição é
feita sob a licença do caminho que ela toca.
