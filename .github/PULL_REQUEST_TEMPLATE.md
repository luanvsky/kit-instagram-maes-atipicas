<!--
Obrigado pela contribuição. Este template existe por um motivo específico: as
três confirmações da seção "Salvaguardas" não são burocracia. Uma delas detecta,
em segundos, a classe de erro que este repositório existe para impedir.
-->

## O que muda

<!-- Uma frase. Se precisar de mais de três, a mudança provavelmente deveria ser dividida. -->

## Por quê

<!--
O problema que isso resolve. Se for uma dívida registrada, cite o código (D-nn)
de docs/roadmap.md. Se for decisão estrutural, referencie o ADR — ou explique por
que um ADR novo é necessário (ver GOVERNANCE.md, seção 3.2).
-->

Dívida: D-<!-- nn -->

## Como verificar

<!-- O comando exato que prova que funciona. -->

```bash
make tudo
```

---

## Salvaguardas

As três primeiras são obrigatórias. Marque o que se aplica; se nenhuma se
aplica, marque a última.

- [ ] **Não introduzi terminologia profissional incorreta.** O material não
      chama a titular de psicóloga, não menciona CRP, psicoterapia ou tratamento
      psicológico. O portão 1 verifica isso automaticamente, mas o portão só
      detecta o que a regra conhece.
- [ ] **Não introduzi promessa de cura, prazo ou resultado**, nem tratei o
      autismo como algo a ser vencido. A escuta é da mãe, não do filho.
- [ ] **Não introduzi nome, foto, história ou qualquer identificação de
      terceiro**, inclusive em comentário, exemplo, teste ou mensagem de commit.
- [ ] Não se aplica: a mudança não toca em conteúdo editorial.

## Efeito nos registros de decisão

- [ ] Não altera `manifest/` nem `manifest/inventario-pii.json`
- [ ] Altera `manifest/` — o novo hash raiz está na mensagem de commit e a
      alteração é intencional <!-- descreva abaixo por que é intencional -->
- [ ] Altera `manifest/inventario-pii.json` — **explique abaixo qual dado novo
      passou a ser aceito, com que finalidade e sob qual base legal**
- [ ] Altera `quality/*.toml` — a justificativa está em comentário no próprio
      arquivo, e o caso de teste correspondente foi adicionado em
      `tests/test_guardrails.py` (violação detectada **e** negação preservada)

## Tipo de mudança

- [ ] `feat` — novo comportamento
- [ ] `fix` — correção de defeito
- [ ] `docs` — apenas documentação
- [ ] `test` — apenas testes
- [ ] `refactor` — sem alteração de comportamento
- [ ] `chore` — manutenção, dependências, CI
- [ ] `conteudo` — material editorial (exige decisão da titular)

## Checklist

- [ ] `make tudo` passa localmente (lint, testes e os quatro portões)
- [ ] Adicionei teste que **falha se esta mudança for revertida**
- [ ] Atualizei a documentação relacionada, incluindo a contagem ou o hash que
      ela cita, se houver
- [ ] Se a mudança contraria um ADR existente, abri um ADR novo em vez de editar
      o antigo
- [ ] Não commitei segredo, credencial, `__pycache__`, `.pytest_cache` ou
      `site/.vercel/`

---

<!--
Se o portão 3 reprovou e você regenerou o manifesto para a CI passar: por favor,
explique aqui por que cada linha de divergência era esperada. Regerar o manifesto
sem investigar apaga a evidência de que o artefato publicado deixou de ser o
artefato aprovado — que é exatamente o evento que este projeto existe para
detectar.
-->
