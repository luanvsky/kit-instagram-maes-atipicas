# ADR 0004 — Governança de dados pessoais como código

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: como tratar a presença inevitável de dados pessoais
  em um repositório de material profissional

## Contexto

Este repositório publica a identidade profissional e o telefone de uma pessoa
física. O nome aparece 48 vezes, o telefone 13, o link `wa.me` 70 e o perfil do
Instagram 25 — **191 ocorrências, 4 categorias**.

Um primeiro reflexo comum é tentar eliminar o dado pessoal: substituir por
placeholders, mover para variáveis de ambiente, gerar na hora do build. Nenhuma
dessas opções serve aqui. O propósito do material **é** divulgar o serviço e
permitir contato. Um kit de Instagram com "FULANO DE TAL" no lugar do nome é um
kit inútil.

O problema, então, não é "como não ter dado pessoal". É outro.

## Problema

**Como distinguir dado pessoal conhecido de dado pessoal desconhecido?**

A diferença é o que importa. O nome no cabeçalho foi colocado ali de propósito,
por decisão da titular, e é benigno. Um CPF que entrou por acidente no rodapé de
uma arte é um incidente. Os dois são "dados pessoais em um repositório". A
diferença entre eles é que um foi decidido e o outro não.

Política em prosa não captura isso. "Não inclua dados pessoais" é ao mesmo tempo
óbvio e inútil: é exatamente o dado pessoal que se quer incluir.

## Decisão

A política de dados pessoais é um **artefato executável com linha de base
versionada**. O que reprova o build não é a presença de dado pessoal — é o
**delta** em relação à linha de base aprovada.

### Estrutura

```
quality/pii.toml                    ← a política: 11 padrões, 3 de ruído
       │
       ▼
scripts/verificar_pii.py            ← compara o corpus com a linha de base
       │
       ▼
manifest/inventario-pii.json        ← a linha de base aprovada (191 ocorrências)
       │
       ▼
tests/test_governanca_de_dados.py   ← 23 testes de invariante
       │
       ▼
docs/governanca-de-dados.md         ← a decisão em linguagem humana
```

### Classificação em três níveis

| Nível | Significado | Comportamento do portão |
|---|---|---|
| `critico` | Nunca pode existir: CPF, cartão, credencial, e-mail, data de nascimento, **nome de terceiro** | Reprovam mesmo se estiverem na linha de base |
| `inventariado` | Existe por decisão: nome da titular, telefone, link `wa.me`, perfil social, identificador de infraestrutura | Aprovados; reprovam se **crescerem** |
| ruído | Padrão estrutural que parece dado pessoal e não é (`@dataclass`, `@` de sintaxe, versão de dependência) | Ignorados, com motivo escrito |

A categoria mais importante é `nome_de_terceiro`. Ela é a única que o corpus real
poderia produzir por acidente — um agradecimento, um depoimento, uma história
contada com nome. É também a que exige mais cuidado técnico: **a detecção de nome
próprio precisa ser sensível a maiúsculas**, porque nome próprio se escreve com
maiúscula. A primeira versão usava `re.IGNORECASE` e produzia seis falsos
positivos; a correção foi remover a insensibilidade a caso dessa regra
específica.

### A linha de base como artefato de decisão

`manifest/inventario-pii.json` não é um relatório. É um **registro de decisão**:
ao ser aprovado em uma revisão, ele afirma "estas 191 ocorrências, nestas 4
categorias, são conhecidas e aceitas". Qualquer alteração posterior aparece no
diff de um pull request e exige aprovação de quem é responsável pelo repositório
(`CODEOWNERS`).

O comando `--atualizar` aceita uma linha de base nova. Ele não é um botão de
"ignorar": é o momento em que alguém decide. A diferença entre os dois é o
processo de revisão, e é por isso que a alteração do arquivo é protegida.

### Vazamentos de infraestrutura também contam

`identificador_de_infraestrutura` é uma categoria `inventariado` porque o
repositório contém `vercel.json` e porque a CLI de deploy cria estado local com
`projectId` e `orgId`. Não é dado pessoal no sentido da LGPD, mas é identificador
de conta e merece o mesmo controle — o que levou ao
[ADR 0003](0003-versionar-o-build-do-site.md).

## Consequências

**Positivas**

- O incidente deixa de ser "alguém percebeu". Passa a ser um `exit 1`.
- A política é revisável por quem não programa: TOML, com motivos em português.
- Ficou explícito, e verificável, que **não há dado pessoal sensível** no
  repositório: sem dado de saúde, sem dado de criança, sem dado de terceiro.
- O desenho é transferível. A mesma estrutura — política declarativa, linha de
  base versionada, teste que reprova o delta — se aplica a outros domínios de
  conformidade (ver [`contexto-de-pesquisa.md`](../contexto-de-pesquisa.md)).

**Negativas**

- Manutenção dupla: uma categoria nova exige alteração coordenada de
  `pii.toml`, `inventario-pii.json`, `governanca-de-dados.md` e as expectativas
  dos testes. É deliberado — a fricção é o controle.
- A varredura é textual e não enxerga dentro de imagens. Rostos e crachás em PNG
  não são detectados. O que existe é verificação de EXIF (zero em 46 arquivos).
  Está declarado como limite na seção 7 de `governanca-de-dados.md`.
- A linha de base pode ser regenerada sem justificativa por quem tiver o comando.
  O controle é processual, não técnico.

## Verificação

```bash
make pii                                        # deve sair com código 0
python -m pytest tests/test_governanca_de_dados.py
```

Estado corrente: **191 ocorrências, 0 críticas, 0 novas, linha de base estável**.

## Referências

- [`docs/governanca-de-dados.md`](../governanca-de-dados.md) — o documento
  normativo.
- [`docs/contexto-de-pesquisa.md`](../contexto-de-pesquisa.md) — por que este
  desenho interessa à linha de pesquisa em governança de dados e transparência.
- Brasil. **Lei nº 13.709/2018**, art. 7º, V e IX.
