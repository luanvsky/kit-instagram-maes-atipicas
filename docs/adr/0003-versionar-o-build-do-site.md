# ADR 0003 — Versionar o build de `site/` e ignorar o estado local da Vercel

- **Status**: aceito
- **Data**: 2026-09-18
- **Contexto de decisão**: o que entra no controle de versão

## Contexto

A pasta `site/` é o que é publicado em produção. Ela contém 13 arquivos na raiz
(entre eles `index.html`, `agenda.html`, `galeria.html`, `trabalho.html`,
`kit.md`, `posts.txt`, `robots.txt`, `vercel.json`, `favicon.png`, `og.png`) e 40
imagens em `site/imagens/`.

Além disso, a CLI da Vercel cria `site/.vercel/` com `project.json` — que
carrega `projectId` e `orgId` da conta de deploy — e `site/.vercelignore`.

## Problema

Três decisões se cruzam:

1. **Versionar `site/` ou gerá-lo no deploy?** A convenção moderna é não
   versionar artefatos de build. Mas `site/index.html` **não é gerado por
   nenhum script**: `preparar_site.py` apenas o valida. Se `site/` fosse
   ignorado, a página pública do serviço — a única que aparece no Google —
   deixaria de estar sob controle de versão. Perder o histórico da página
   pública é perder a capacidade de saber o que estava no ar em determinada data.
2. **Versionar `site/imagens/` ou não?** São 40 arquivos redimensionados,
   derivados de `imagens/`. São artefato puro. Mas são também exatamente o que
   está publicado, e a diferença entre o que foi aprovado e o que foi ao ar é o
   que se quer poder auditar.
3. **Versionar `site/.vercel/`?** Não. `projectId` e `orgId` são identificadores
   da conta. Não são segredo no sentido criptográfico, mas são estado local de
   máquina, específicos de quem fez o deploy, e não têm valor para contribuidor
   algum.

## Decisão

1. **`site/` é versionado integralmente**, com uma exceção explícita.
2. **`site/imagens/` é versionado.** O custo de armazenamento é irrelevante
   (≈7 MB no total) e o ganho é a rastreabilidade entre arte aprovada e arte
   publicada.
3. **`site/.vercel/` é ignorado**, via `.gitignore`, com teste que verifica a
   exclusão em dois níveis: `git check-ignore` confirma a regra e
   `git ls-files` confirma que nenhum arquivo está de fato rastreado.
4. **`site/.vercelignore` é versionado.** É configuração legítima, não estado de
   máquina, e descreve o que não deve subir no deploy:
   `.vercel`, `.env`, `.env.*`, `.gitignore`, `*.log`, `__pycache__/`.

A distinção entre (3) e (4) é fina e vale registrar: **o nome do arquivo começa
com `.vercel`, mas isso não o torna sensível.** O controle é sobre o diretório
`.vercel/`, não sobre o prefixo do nome. A primeira versão de um dos testes
usava correspondência por substring (`.vercel` em qualquer posição do caminho) e
acusava `site/.vercelignore` como vazamento. O teste foi corrigido para comparar
**componentes de caminho**, não substrings.

## Consequências

**Positivas**

- O que está no ar é reproduzível a partir de uma revisão do repositório.
- A página pública tem histórico, o que permite responder "o que estava
  publicado em 20/09/2026?" com um `git show`.
- O manifesto de integridade ([ADR 0005](0005-manifesto-de-integridade.md)) cobre
  `site/` e, portanto, atesta o que foi publicado.

**Negativas**

- Duplicação: cada arte existe duas vezes (original em `imagens/`, redimensionada
  em `site/imagens/`). O custo é de armazenamento, não de consistência, porque
  um teste verifica que as duas cópias coincidem quando deveriam coincidir e
  diferem quando deveriam diferir.
- Ruído de diff: regerar as artes produz 40 arquivos alterados em um commit.
  Mitigado por `.gitattributes`, que marca PNG como binário.
- Churn de sincronização: o repositório vive dentro de uma pasta sincronizada do
  OneDrive, e o diretório `.git` é sensível a isso. É um risco conhecido, não
  resolvido.

## Verificação

- `tests/test_governanca_de_dados.py::test_estado_local_da_vercel_nao_esta_rastreado`
- `tests/test_governanca_de_dados.py::test_estado_local_da_vercel_nao_esta_no_indice_git`
- `tests/test_governanca_de_dados.py::test_vercelignore_permanece_versionado`
- `tests/test_governanca_de_dados.py::test_projeto_json_da_vercel_nao_vai_para_o_manifesto`
- `tests/test_artefatos.py::test_kit_publicado_e_igual_a_fonte`
