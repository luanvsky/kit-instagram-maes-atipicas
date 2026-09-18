# Política de segurança

> **Resumo.** Reporte vulnerabilidades e vazamento de dado pessoal pelos canais
> privados abaixo — **não** abra issue pública. Este projeto trata vazamento de
> dado pessoal como incidente de segurança, com o mesmo rigor de uma falha de
> código.

---

## 1. Escopo

Este repositório tem uma superfície técnica pequena: três geradores Python, três
verificadores, uma suíte de teste e arquivos estáticos. Isso reduz, mas não
elimina, as classes de problema aplicáveis.

### Dentro do escopo

| Classe | Exemplo |
|---|---|
| **Vazamento de dado pessoal** | Dado de terceiro no material publicado; segredo em arquivo versionado; identificador de conta em manifesto |
| **Falha nos guardrails** | Salvaguarda ética que pode ser contornada; termo proibido que o portão não detecta |
| **Falha nos verificadores** | Falso negativo ou falso positivo explorável em `verificar_conteudo.py` ou `verificar_pii.py` |
| **Falha de integridade** | Modo de alterar um artefato publicado sem que o manifesto detecte |
| **Injeção em artefato gerado** | Conteúdo que escapa para HTML sem escape; path traversal nos geradores |
| **Cadeia de suprimentos** | Comprometimento de dependência; ação de CI que executa código não revisado |
| **Configuração de deploy** | Exposição acidental de `site/.vercel/`; `robots.txt` que deixe a área de trabalho indexável |

### Fora do escopo

| Fora | Motivo |
|---|---|
| A plataforma Vercel | Não é operada por este projeto — reporte a eles |
| A plataforma GitHub | Idem |
| A plataforma WhatsApp / Meta | Idem |
| O sistema operacional do contribuidor | Idem |
| Engenharia social contra a titular | Reporte ao GitHub Trust & Safety |
| Exposição do nome e telefone **profissionais** | São publicados **de propósito** — ver [`docs/governanca-de-dados.md`](./docs/governanca-de-dados.md) |

> **Nota importante sobre o último item.** O nome, o telefone e o perfil de
> Instagram da titular aparecem neste repositório porque são o material de
> divulgação do serviço dela. Isso é inventariado, aprovado e monitorado. **Não é
> um vazamento.** Se você acha que deveriam ser removidos, abra uma issue de
> discussão — não um relatório de segurança.

---

## 2. Como reportar

### Canais privados

| Canal | Uso |
|---|---|
| **GitHub Security Advisories** | Recomendado. Aba *Security* → *Report a vulnerability* neste repositório. É privado entre você e os mantenedores |
| **Contato direto da titular** | Para incidentes que envolvam dado pessoal dela, o contato publicado na [página pública](https://dianacard.vercel.app) |

**Não abra issue pública para relatar vulnerabilidade ou vazamento de dado
pessoal.** Uma issue pública descrevendo um vazamento é, ela mesma, uma
divulgação do vazamento.

### O que incluir

Um relatório útil contém:

1. **Classe do problema** — dado pessoal, guardrail, integridade, injeção,
   dependência, deploy.
2. **Impacto concreto** — o que um atacante consegue fazer, e quem é afetado.
3. **Reprodução mínima** — comando ou trecho de arquivo.
4. **Evidência de que é explorável** — um PoC, mesmo que em texto.
5. **Se já está público** — para que a prioridade seja ajustada.

Se você não tiver certeza de que é um problema, **reporte mesmo assim**. Um falso
positivo custa alguns minutos de análise; um falso negativo pode custar o
material da titular.

### Prazos de resposta

Projeto mantido por voluntário, sem SLA formal. Os alvos são:

| Etapa | Alvo |
|---|---|
| Confirmação de recebimento | 7 dias |
| Avaliação inicial e classificação | 14 dias |
| Correção de dado pessoal exposto | **Prioridade máxima** |
| Correção de falha em guardrail | 30 dias |
| Correção de falha de integridade | 30 dias |

---

## 3. O que conta como incidente de dado pessoal

Este projeto trata **dado pessoal desconhecido** como incidente. Isso significa
que a definição de incidente aqui é mais ampla do que a de um vazamento clássico:

| Situação | É incidente? |
|---|---|
| Aparece CPF, cartão, credencial ou e-mail no repositório | **Sim** |
| Aparece nome, foto ou história de paciente | **Sim** |
| Aparece dado de terceiro de qualquer natureza | **Sim** |
| Aparece um número de telefone diferente do oficial | **Sim** |
| Uma categoria de dado pessoal nova entra no material | **Sim** — mesmo que não seja crítica |
| `site/.vercel/project.json` é versionado | **Sim** — identificador de conta |
| Um arquivo de segredo é commitado | **Sim** |
| O nome e telefone profissionais aparecem onde sempre apareceram | Não — é inventariado |

A quinta linha é o que distingue este projeto. Uma categoria nova **não é
automaticamente um vazamento**, mas é uma decisão que precisa ser tomada por uma
pessoa. A CI a trata como incidente até que a linha de base seja atualizada
conscientemente. Ver [ADR 0004](./docs/adr/0004-governanca-de-dados-como-codigo.md).

---

## 4. Controles implementados

| Controle | Onde |
|---|---|
| Varredura de terminologia e ética | `quality/guardrails.toml` + `scripts/verificar_conteudo.py` |
| Inventário de dado pessoal com linha de base | `quality/pii.toml` + `scripts/verificar_pii.py` |
| Proibição de dado crítico | Categoria `critico` em `pii.toml` |
| Detecção de nome de terceiro **case-sensitive** | Regra `nome_de_terceiro` |
| Atestação de integridade | `manifest/artefatos.sha256` (165 arquivos) |
| Exclusão de estado local sensível | `.gitignore` + teste em dois níveis |
| Bloqueio de indexação da área de trabalho | `site/robots.txt` + `noindex` |
| Ausência de metadados em imagem | Verificado em 46 PNGs (zero EXIF) |
| Revisão obrigatória em caminhos sensíveis | `.github/CODEOWNERS` |
| Dependência única, com faixa declarada | `Pillow>=10,<13` |

### O que **não** está coberto

Declarado em [`docs/governanca-de-dados.md`](./docs/governanca-de-dados.md) e
[`docs/portoes-de-qualidade.md`](./docs/portoes-de-qualidade.md):

- A varredura de PII é **textual** e não enxerga dentro de imagens.
- `docs/`, `scripts/` e `tests/` ficam **fora** do escopo da varredura de conteúdo,
  porque precisam citar os termos proibidos.
- A detecção é **lexical**; um eufemismo inédito não é pego.
- A linha de base pode ser regerada sem justificativa técnica — o controle é
  processual (`CODEOWNERS`), não técnico.
- O histórico do Git preserva dado removido. É a razão pela qual dado de cliente é
  proibido por princípio, e não apenas desencorajado.

Se você encontrar um caminho que explore qualquer um destes limites, é exatamente
o tipo de relatório que interessa.

---

## 5. Práticas para contribuidores

| Prática | Regra |
|---|---|
| Segredos | Nunca commite token, senha, chave ou `.env`. Use variável de ambiente local |
| Dado de cliente | **Nunca.** Nenhuma conversa, sessão, anamnese ou identificação de terceiro entra neste repositório |
| Imagens | Remova metadados EXIF antes de commitar. As 46 artes atuais têm zero |
| Dependências | Justifique no PR. A superfície é mantida pequena por decisão |
| Ações de CI | Use versão fixada; não execute script de terceiro não revisado |
| Publicação | `site/` só recebe conteúdo que passou pelos quatro portões |

### Se você commitou um segredo por engano

1. **Revogue o segredo imediatamente.** Antes de qualquer outra coisa. Um segredo
   commitado deve ser considerado comprometido no instante do commit.
2. Reporte pelo canal privado.
3. **Não** tente reescrever o histórico sozinho. O histórico deste repositório é
   uma garantia de auditabilidade; reescrevê-lo tem consequências que precisam ser
   avaliadas em conjunto.

Reescrever o histórico não é a primeira resposta, e há uma razão específica neste
projeto: o valor de auditoria do histórico do Git é declarado em
[`docs/catalogo-de-artefatos.md`](./docs/catalogo-de-artefatos.md) e
[`docs/contexto-de-pesquisa.md`](./docs/contexto-de-pesquisa.md). Apagá-lo resolve
um problema criando outro.

---

## 6. Versões suportadas

O projeto não publica releases versionadas de software — o versionamento em
[`CHANGELOG.md`](./CHANGELOG.md) refere-se ao **material** e à sua infraestrutura.
Correções de segurança são aplicadas no branch principal.

| Versão | Suporte |
|---|---|
| Branch principal | ✅ Ativo |
| Tags anteriores | ❌ Não suportadas |

---

## 7. Reconhecimento

Quem reporta vulnerabilidade válida é creditado no `CHANGELOG.md`, salvo se pedir
anonimato. Este projeto não tem programa de recompensa financeira.

---

## 8. Divulgação responsável

Pedimos que você:

- dê prazo razoável para correção antes de divulgar;
- não acesse, altere nem destrua dado que não seja seu;
- não use dado pessoal de terceiro como parte da demonstração;
- não explore a falha além do necessário para demonstrá-la.

Em contrapartida: não tomaremos ação legal contra pesquisa de segurança conduzida
de boa-fé dentro deste escopo, e reconheceremos sua contribuição.

Reportar uma falha em um guardrail não é atacar o projeto — é melhorá-lo. Este
repositório existe, em parte, para tornar visível a diferença entre um controle
que funciona e um controle que apenas parece funcionar.
