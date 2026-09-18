# Governança de dados pessoais

> Este documento é a fonte de verdade sobre **quais dados pessoais existem neste
> repositório, por que existem, sob qual base legal, quem responde por eles e
> como sua integridade é verificada**. A versão legível por máquina desta mesma
> política está em [`quality/pii.toml`](../quality/pii.toml) e é executada pelo
> portão `scripts/verificar_pii.py`.

---

## 1. Enquadramento

Este é o repositório de um serviço profissional real, prestado por uma pessoa
física identificada. Ele **não** é um repositório anonimizado de pesquisa. A
escolha de projeto não foi remover os dados pessoais — isso tornaria o material
inútil, porque o objetivo é divulgar um serviço e permitir contato — mas sim
**tornar sua presença conhecida, classificada, versionada e monitorada**.

A tese operacional é uma linha só:

> Dado pessoal **inventariado** é governança.
> Dado pessoal **desconhecido** é incidente.

Todo o aparato abaixo existe para sustentar essa distinção. Um inventário que
ninguém confere apodrece; por isso o inventário é um teste que quebra a
integração contínua quando muda sem decisão explícita.

### Princípios adotados

| Princípio | Tradução concreta neste repositório |
|---|---|
| Finalidade determinada | Cada categoria de dado tem finalidade escrita na política, não inferida |
| Minimização | Não existe dado pessoal sem motivo registrado; o que é crítico é proibido por regra |
| Exatidão | Divergências de grafia são detectadas e registradas, não normalizadas em silêncio |
| Transparência | O inventário é público dentro do repositório e legível por máquina |
| Responsabilidade | O titular responde pelo conteúdo; a engenharia responde pelos controles |
| Prestação de contas | Cada categoria carrega motivo, base legal e documento de referência |

---

## 2. Base legal

O projeto se apoia na **Lei nº 13.709/2018 (LGPD)**:

- **Art. 7º, V — execução de contrato**: o contato divulgado é o canal pelo qual
  a própria titular presta o serviço. Sem ele, o material de divulgação não
  cumpre a função.
- **Art. 7º, IX — legítimo interesse**: a identidade profissional e a
  especialidade declarada são informação necessária para que a pessoa
  interessada saiba com quem está falando.

Não há tratamento de dado pessoal sensível (art. 5º, II) neste repositório. Não
há dado de saúde, não há dado de criança ou adolescente, não há dado biométrico,
não há dado de origem racial ou étnica, não há convicção religiosa.

> **Nota deliberada.** A ausência de dado sensível aqui é um resultado de
> projeto, não um acaso. O material se dirige à **mãe**, e é dela a escuta. O
> filho não é sujeito do conteúdo — apenas contexto de vida da mãe que procura o
> serviço. Essa decisão editorial é o que impede o repositório de carregar dado
> de saúde de terceiro.

---

## 3. Inventário verificado

Números obtidos pela execução de `python scripts/verificar_pii.py` sobre a
revisão corrente. O portão **reprova** se qualquer número aqui crescer sem que a
linha de base seja atualizada conscientemente.

| Categoria | Severidade | Ocorrências | Onde aparece | Finalidade |
|---|---|---|---|---|
| `nome_da_titular` | inventariado | 67 | Agenda, kit, posts, `site/index.html`, `foto-perfil.jpg` | Autoria e identificação profissional |
| `telefone_da_titular` | inventariado | 25 | Agenda, kit, posts, artes, `site/index.html` | Canal de contato do serviço |
| `link_whatsapp` | inventariado | 73 | Agenda (21 dias), `site/index.html` | Conversão e contato direto |
| `perfil_social` | inventariado | 26 | Kit, agenda, artes | Perfil público profissional |
| **Total** | | **191** | 4 categorias, 0 críticas | |

### O que **não** existe — e é verificado

| Categoria proibida | Regra | Verificação |
|---|---|---|
| CPF | `cpf` | `tests/test_governanca_de_dados.py::test_inventario_nao_tem_dado_critico` |
| Cartão de crédito | `cartao_de_credito` | idem |
| Credencial, token, senha | `credencial` | idem + `test_nenhum_arquivo_de_segredo_versionado` |
| Endereço de e-mail | `email` | idem |
| Data de nascimento | `data_de_nascimento` | idem |
| **Nome de terceiro** | `nome_de_terceiro` | idem, **case-sensitive** |
| Chave privada ou certificado | — | `test_nenhuma_chave_privada_no_repositorio` |

A regra `nome_de_terceiro` é a mais importante da lista e a mais frágil. Ela
precisa ser **sensível a maiúsculas e minúsculas**, porque nome próprio se
escreve com maiúscula. A primeira versão da regra usava `re.IGNORECASE` e
produzia seis falsos positivos por corresponder a palavras comuns em minúsculas.
Um portão que grita errado é desligado em uma semana; o ajuste foi feito para que
ele continue sendo levado a sério.

---

## 4. Ciclo de vida do dado

```
   origem                inventário             verificação            publicação
   ──────                ──────────             ───────────            ───────────
   A titular      ──►    quality/pii.toml  ──►  verificar_pii.py  ──►   site/ (Vercel)
   fornece o             declara padrão,        compara com a          material público
   conteúdo              categoria, motivo      linha de base
                              │                       │
                              │                       ▼
                              │               manifest/inventario-pii.json
                              │               (linha de base aprovada)
                              ▼
                        docs/governanca-de-dados.md
                        (este documento: a decisão legível por humanos)
```

### Retenção

| Dado | Prazo | Justificativa |
|---|---|---|
| Conteúdo do ciclo (21 dias) | Enquanto o ciclo estiver em uso | É o produto do serviço |
| Linha de base de PII | Indefinida, versionada | É o registro histórico das decisões |
| Manifesto de integridade | Indefinida, versionado | Prova de qual revisão foi publicada |
| Cache de ferramentas | Efêmero | Removido por `make limpar`; ignorado pelo Git |

Não há dado de cliente neste repositório. Nenhum contato, nenhuma conversa,
nenhuma anamnese, nenhum registro de sessão. Se algum dia houver, ele não pode
entrar aqui: o lugar dele é um sistema com controle de acesso, não um
repositório de material de divulgação.

### Eliminação

A remoção do material do ar é feita por republicação da pasta `site/`, não por
edição de arquivos deste repositório. A titular pode solicitar a remoção da
identidade a qualquer momento; o procedimento é: atualizar `quality/pii.toml`
para a nova realidade, regenerar a linha de base com `--atualizar`, regenerar
artes e agenda, e republicar. O histórico do Git preserva a versão anterior, o
que é desejável para auditoria e indesejável para esquecimento — esse conflito
é registrado na seção 7.

---

## 5. Divergências conhecidas

Registrar um problema é parte do controle. Estas duas divergências foram
**encontradas pelos testes**, não por inspeção manual, e estão abertas:

### 5.1 Duas grafias para o mesmo telefone

O material escreve o mesmo número de duas formas:

- `(79) 9 9816-9562` — forma nacional, com o nono dígito do celular. É a forma
  usada no corpo do conteúdo, nas artes e no link `wa.me`.
- `79 9816-9562` — forma sem o nono dígito, presente no metadado schema.org
  `"telephone"` em [`site/index.html`](../site/index.html), grafada como
  `+55 79 9816-9562`.

Das 8 ocorrências registradas na linha de base para essa segunda forma, **7 são a
documentação da própria divergência** — este documento, o `CHANGELOG.md`, o
[`roadmap.md`](roadmap.md) e o teste de regressão — e uma é o metadado real. O
portão 2 não distingue texto que descreve o dado de texto que o contém: sua
promessa é que nenhum dado pessoal **novo** apareça sem ser visto, e um inventário
que excluísse a documentação esconderia o próprio registro que o torna auditável.

São a mesma linha telefônica, mas o metadado é lido por máquina — motores de
busca e assistentes podem exibir a forma incompleta. O teste
`test_telefone_inventariado_e_o_oficial` garante que **não surja um número novo**;
a correção da grafia do metadado está em [`roadmap.md`](roadmap.md) e depende de
decisão da titular, porque alterar o número exibido publicamente é decisão dela,
não da engenharia.

### 5.2 Como as divergências passam a ser tratadas

Enquanto a correção não acontece, a divergência vive em três lugares ao mesmo
tempo: na política, neste documento e na lista de dívidas do roadmap. Quando
for corrigida, os três mudam na mesma revisão — e a linha de base de PII terá de
ser regenerada, o que é o comportamento desejado: a mudança fica visível no
histórico.

---

## 6. Controles implementados

| Controle | Artefato | Reprovável? |
|---|---|---|
| Política legível por máquina | `quality/pii.toml` | — |
| Inventário com linha de base | `scripts/verificar_pii.py` | Sim, `exit 1` |
| Linha de base versionada | `manifest/inventario-pii.json` | — |
| Testes de invariante | `tests/test_governanca_de_dados.py` | Sim |
| Exclusão de estado local sensível | `.gitignore`, `test_estado_local_da_vercel_nao_esta_no_indice_git` | Sim |
| Prova de integridade | `scripts/gerar_manifesto.py` | Sim, `exit 1` |
| Separação público/privado | `site/robots.txt` | — |

### A separação entre público e privado

O repositório tem duas saídas com políticas de indexação opostas, e a distinção
é intencional:

- [`site/index.html`](../site/index.html) é a **página pública** do serviço. É
  indexável e contém cinco links `wa.me`. É para ser encontrada.
- `site/agenda.html`, `site/galeria.html`, `site/trabalho.html`, `site/kit.md` e
  `site/posts.txt` são a **área de trabalho**. Carregam `noindex` e são
  bloqueadas em `site/robots.txt`. São ferramentas da titular, não vitrine.

A regra é: **o que ajuda a ser encontrada é público; o que ajuda a trabalhar é
privado.** O material da área de trabalho está disponível por URL direta porque a
titular precisa dele no celular durante o dia — mas não é oferecido aos
buscadores.

---

## 7. Limites conhecidos e riscos residuais

Limites declarados, não escondidos:

1. **Verificação por padrão, não por compreensão.** O portão encontra formas
   previsíveis de dado pessoal. Um nome de terceiro escrito de maneira atípica
   pode escapar. A rede de segurança real é a revisão humana de cada conteúdo
   novo — o portão reduz a chance de erro, não a elimina.
2. **Imagens não são analisadas.** Rostos, crachás e telas fotografadas em PNG
   não são inspecionados pelo portão de PII. O que existe é uma verificação
   separada de metadados EXIF (ver `tests/test_artefatos.py`), que confirma que
   as artes não carregam geolocalização nem dados de câmera. **Zero EXIF em 46
   arquivos** é um resultado medido, não presumido.
3. **O histórico do Git preserva o passado.** Um dado removido do conteúdo
   continua no histórico. O direito de eliminação, nesse ponto, conflita com a
   exigência de auditabilidade. A mitigação adotada é: nunca introduzir aqui o
   que não puder permanecer no histórico. É a razão pela qual dado de cliente é
   proibido por princípio, e não apenas desencorajado.
4. **Não há controle de acesso por linha de dado.** O controle é binário:
   repositório privado, com convite para quem contribui. Não há mascaramento
   seletivo nem campo cifrado, porque não há dado que precise disso.
5. **A linha de base é uma decisão humana registrada.** `--atualizar` regenera a
   linha de base sem exigir justificativa. O controle é o processo de revisão de
   pull request: a alteração do arquivo aparece no diff e precisa de aprovação
   explícita (`CODEOWNERS`).

---

## 8. Direitos do titular e canal

A titular é, ao mesmo tempo, a pessoa cujos dados estão no material e a
responsável pelo serviço. Ela decide o que é publicado, e pode alterar ou
remover a qualquer momento. O canal de exercício dos direitos de qualquer
terceiro que se reconheça no material é o contato publicado na página pública.

A responsabilidade técnica pela manutenção dos controles aqui descritos é de
quem mantém este repositório, conforme [`GOVERNANCE.md`](../GOVERNANCE.md).

---

## 9. Revisão deste documento

Este documento deve ser revisado quando qualquer uma destas condições ocorrer:

- nova categoria de dado pessoal entrar no material;
- mudança na legislação aplicável;
- mudança na política `quality/pii.toml`;
- incidente que revele limite não previsto na seção 7;
- incorporação de conteúdo de cliente ao material publicado.

A revisão atualiza, na mesma alteração: este documento, `quality/pii.toml`, a
linha de base em `manifest/inventario-pii.json` e as expectativas de
`tests/test_governanca_de_dados.py`.

---

## Referências

- Brasil. **Lei nº 13.709, de 14 de agosto de 2018** — Lei Geral de Proteção de
  Dados Pessoais.
- [`docs/contexto-de-pesquisa.md`](contexto-de-pesquisa.md) — a ponte entre este
  controle e a linha de pesquisa em governança de dados e transparência.
- [`docs/portoes-de-qualidade.md`](portoes-de-qualidade.md) — como os portões
  são executados e o que cada um reprova.
- [`docs/adr/0004-governanca-de-dados-como-codigo.md`](adr/0004-governanca-de-dados-como-codigo.md)
  — a decisão de tratar a política de dados pessoais como código executável.
