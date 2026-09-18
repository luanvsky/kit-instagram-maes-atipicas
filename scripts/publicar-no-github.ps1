# =============================================================================
# scripts\publicar-no-github.ps1 — publica este projeto no GitHub, uma vez
# =============================================================================
# Por que este script existe em vez de um passo a passo
# -----------------------------------------------------
# A publicação exige autenticação humana (login no GitHub). Nenhuma automação
# pode contornar isso, e não deve tentar: guardar um token de escrita em
# repositório é exatamente o tipo de atalho que este projeto existe para não
# tomar. O que pode ser automatizado é todo o resto — e é o resto que dá errado
# quando feito à mão: esquecer de preencher o marcador de handle, publicar com o
# repositório em estado que não passa nos próprios portões, ou publicar como
# público um material que contém nome e telefone de uma pessoa real.
#
# O script é idempotente: pode ser executado duas vezes sem estragar nada.
#
# O que ele faz, na ordem
# -----------------------
#   1. roda os portões de qualidade locais (não publica o que não passa)
#   2. confere git e gh, instalando o gh via winget se faltar
#   3. autentica no GitHub (interativo, uma única vez)
#   4. descobre o handle da conta e o nome do titular
#   5. troca os marcadores (handle e copyright) nos arquivos
#   6. regera o manifesto de integridade e reconfere os portões
#   7. git init + commit inicial + criação do repositório remoto e push
#
# O repositório é criado PRIVADO por padrão, e isso não é timidez: o material
# contém o nome e o telefone de uma profissional real e o calendário editorial
# dela. Ver docs/governanca-de-dados.md. Para tornar público depois, use
# `gh repo edit --visibility public` — e só depois de revisar manifest/inventario-pii.json.
#
# Uso
# ---
#   powershell -ExecutionPolicy Bypass -File scripts\publicar-no-github.ps1
#   powershell -ExecutionPolicy Bypass -File scripts\publicar-no-github.ps1 -Nome kit-instagram-maes-atipicas -Publico:$false
#   powershell -ExecutionPolicy Bypass -File scripts\publicar-no-github.ps1 -Simular   # mostra o plano, não altera nada
# -----------------------------------------------------------------------------

[CmdletBinding()]
param(
    [string]$Nome = 'kit-instagram-maes-atipicas',
    [string]$Titular,
    [string]$Descricao = 'Pipeline editorial reproduzível e auditável para o material de Instagram de uma psicanalista de mães atípicas: salvaguardas éticas como código, inventário de dados pessoais e atestação de integridade por SHA-256.',
    [switch]$Publico,
    [switch]$Simular,
    [switch]$SemPortoes
)

$ErrorActionPreference = 'Stop'
try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    $OutputEncoding = [System.Text.Encoding]::UTF8
} catch { }
$env:PYTHONIOENCODING = 'utf-8'

$raiz = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $raiz

$linha = '=' * 78

function Titulo([string]$texto) {
    Write-Host ''
    Write-Host $linha
    Write-Host "  $texto"
    Write-Host $linha
}

function Passo([string]$texto) { Write-Host "  -> $texto" }
function Aviso([string]$texto) { Write-Host "  !! $texto" -ForegroundColor Yellow }
function Erro([string]$texto) { Write-Host "  xx $texto" -ForegroundColor Red }

function Confirmar([string]$pergunta) {
    if ($Simular) { return $true }
    $resposta = Read-Host "  ? $pergunta [s/N]"
    return ($resposta -match '^[sSyY]')
}

Titulo "PUBLICAR NO GITHUB — $Nome"
Write-Host "  Raiz   : $raiz"
Write-Host "  Destino: $(if ($Publico) { 'PUBLICO' } else { 'privado' })"
if ($Simular) { Aviso 'Modo simulacao: nada sera alterado no disco nem no GitHub.' }

# -----------------------------------------------------------------------------
# 1. Portões de qualidade
# -----------------------------------------------------------------------------
if (-not $SemPortoes) {
    Titulo '1/7  Portoes de qualidade'
    Write-Host '  Nao se publica o que nao passa nos proprios portoes. Se esta etapa'
    Write-Host '  falhar, corrija antes de continuar.'

    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'verificar-tudo.ps1')
    if ($LASTEXITCODE -ne 0) {
        Erro 'Os portoes reprovaram. Corrija e rode de novo.'
        exit 1
    }
    Passo 'Portoes aprovados.'
} else {
    Titulo '1/7  Portoes de qualidade — PULADOS (-SemPortoes)'
    Aviso 'Publicar sem rodar os portoes e aceitar que a CI talvez reprove o commit inicial.'
}

# -----------------------------------------------------------------------------
# 2. git e gh
# -----------------------------------------------------------------------------
Titulo '2/7  Ferramentas'

$git = Get-Command git -ErrorAction SilentlyContinue
if (-not $git) {
    Erro 'git nao encontrado. Instale o Git for Windows e rode de novo.'
    exit 1
}
Passo "git: $(& git --version)"

$gh = Get-Command gh -ErrorAction SilentlyContinue
$ghBin = 'gh'
if (-not $gh) {
    Aviso 'gh (GitHub CLI) nao encontrado.'
    if (Confirmar 'Instalar o GitHub CLI via winget agora?') {
        if ($Simular) {
            Passo '[simulado] winget install GitHub.cli'
        } else {
            & winget install --id GitHub.cli --source winget --accept-package-agreements --accept-source-agreements
            # O winget altera o PATH da maquina, mas nao o desta sessao: por isso
            # o caminho e resolvido explicitamente em vez de confiar no PATH.
            $candidato = Join-Path $env:ProgramFiles 'GitHub CLI\gh.exe'
            if (Test-Path -LiteralPath $candidato) {
                $ghBin = $candidato
                Passo "gh instalado em $candidato"
                Aviso 'Feche e reabra o terminal para o comando gh ficar disponivel globalmente.'
            } else {
                Erro 'Instalacao do gh nao localizada. Abra um terminal novo e rode este script outra vez.'
                exit 1
            }
        }
    } else {
        Erro 'Sem gh nao ha como criar o repositorio remoto. Nada foi alterado.'
        exit 1
    }
} else {
    $ghBin = $gh.Source
}

# -----------------------------------------------------------------------------
# 3. Autenticação
# -----------------------------------------------------------------------------
Titulo '3/7  Autenticacao'

if ($Simular) {
    Passo '[simulado] gh auth status'
    $usuario = 'luanvsky'
} else {
    & $ghBin auth status 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Aviso 'Nao autenticado. O navegador vai abrir para o login.'
        Write-Host '  Escolha HTTPS, autentique no navegador e conceda os escopos pedidos.'
        & $ghBin auth login --hostname github.com --git-protocol https --web
        if ($LASTEXITCODE -ne 0) {
            Erro 'Autenticacao nao concluida. Nada foi alterado.'
            exit 1
        }
    }
    $usuario = (& $ghBin api user --jq '.login' 2>&1 | Select-Object -First 1).Trim()
    if (-not $usuario -or $usuario -notmatch '^[\w.-]+$') {
        Erro "Nao foi possivel descobrir o handle da conta (recebido: '$usuario')."
        exit 1
    }
    Passo "Autenticado como: $usuario"
}

# -----------------------------------------------------------------------------
# 4. Titular do copyright
# -----------------------------------------------------------------------------
Titulo '4/7  Titular do copyright'

if (-not $Titular) {
    if ($Simular) {
        $Titular = 'TITULAR-EXEMPLO'
    } else {
        Write-Host '  Este nome vai para o copyright do codigo (LICENSE-CODE) e para o'
        Write-Host '  campo de autoria do CITATION.cff. Pode ser pessoa fisica ou juridica.'
        $Titular = (Read-Host '  Nome do titular').Trim()
    }
}
if ([string]::IsNullOrWhiteSpace($Titular)) {
    Erro 'Titular vazio. O copyright nao pode ficar em branco — e ele que sustenta a licenca.'
    exit 1
}
Passo "Titular: $Titular"

# -----------------------------------------------------------------------------
# 5. Substituição dos marcadores
# -----------------------------------------------------------------------------
Titulo '5/7  Marcadores'

$substituicoes = @(
    @{ Marcador = 'SEU-USUARIO'; Valor = $usuario; Onde = 'todos' },
    @{ Marcador = 'TITULAR-DO-REPOSITORIO'; Valor = $Titular; Onde = 'CITATION.cff' },
    @{ Marcador = 'SUBSTITUIR'; Valor = $usuario; Onde = 'CITATION.cff' },
    @{ Marcador = '<TITULAR DO REPOSITÓRIO>'; Valor = $Titular; Onde = 'LICENSE-CODE' }
)

# Só arquivos de texto sob a cobertura do manifesto. `manifest/` fica de fora
# porque é regenerado logo abaixo; `.git` fica de fora por obviedade.
#
# O próprio script fica de fora pelo mesmo motivo que a tabela de marcadores
# existe: ele é a *declaração* do que se substitui. Sem esta exclusão, a primeira
# execução troca `SEU-USUARIO` pelo handle dentro da própria tabela e, a partir
# dali, o script substitui o handle em vez do marcador.
$proprio = (Resolve-Path -LiteralPath $PSCommandPath).Path
$alvos = Get-ChildItem -LiteralPath $raiz -Recurse -File |
    Where-Object {
        $_.FullName -ne $proprio -and
        $_.FullName -notmatch '[\\/](\.git|manifest|__pycache__|\.pytest_cache|\.ruff_cache|\.vercel)[\\/]' -and
        $_.Extension -notin @('.png', '.jpg', '.jpeg', '.ico', '.woff', '.woff2', '.ttf')
    }

$alterados = @()
foreach ($item in $substituicoes) {
    $encontrados = @()
    foreach ($arquivo in $alvos) {
        $aplicavel = switch ($item.Onde) {
            'todos' { $true }
            default { $arquivo.Name -eq $item.Onde }
        }
        if (-not $aplicavel) { continue }

        $texto = [System.IO.File]::ReadAllText($arquivo.FullName)
        if ($texto.Contains($item.Marcador)) {
            $encontrados += $arquivo
            if (-not $Simular) {
                $novo = $texto.Replace($item.Marcador, $item.Valor)
                # O BOM e decidido pelos bytes originais do arquivo. Um
                # `UTF8Encoding($false)` fixo aqui apagava o `EF BB BF` de todo
                # arquivo que contivesse um marcador — foi o que aconteceu com o
                # proprio `publicar-no-github.ps1` na primeira publicacao, que
                # deixou de rodar no Windows PowerShell 5.1. Ver docs/adr/0008.
                $original = [System.IO.File]::ReadAllBytes($arquivo.FullName)
                $tinhaBom = ($original.Length -ge 3 -and $original[0] -eq 0xEF -and $original[1] -eq 0xBB -and $original[2] -eq 0xBF)
                [System.IO.File]::WriteAllText($arquivo.FullName, $novo, (New-Object System.Text.UTF8Encoding($tinhaBom)))
            }
        }
    }
    if ($encontrados.Count -eq 0) {
        Passo "$($item.Marcador): nenhuma ocorrencia (ja substituido)"
    } else {
        Passo "$($item.Marcador): $($encontrados.Count) arquivo(s) -> $($item.Valor)"
        $alterados += $encontrados.FullName
    }
}

if (-not $Simular -and (Test-Path -LiteralPath (Join-Path $raiz 'scripts\normalizar_eol.py'))) {
    & python (Join-Path $raiz 'scripts\normalizar_eol.py') --aplicar | Out-Null
}

# -----------------------------------------------------------------------------
# 6. Manifesto e reverificação
# -----------------------------------------------------------------------------
Titulo '6/7  Manifesto de integridade'

if ($Simular) {
    Passo '[simulado] python scripts/gerar_manifesto.py'
} else {
    & python (Join-Path $raiz 'scripts\gerar_manifesto.py')
    if ($LASTEXITCODE -ne 0) {
        Erro 'Falha ao gerar o manifesto.'
        exit 1
    }
    $json = Get-Content -LiteralPath (Join-Path $raiz 'manifest\artefatos.json') -Raw | ConvertFrom-Json
    Passo "Manifesto: $($json.total_de_arquivos) arquivos, $($json.total_de_bytes) bytes"
    Passo "Hash raiz: $($json.hash_raiz)"
    Write-Host ''
    Write-Host '  Registre este hash raiz na mensagem do commit inicial. Ele identifica'
    Write-Host '  exatamente o conjunto de artefatos publicados neste momento.'
}

# -----------------------------------------------------------------------------
# 7. Repositório
# -----------------------------------------------------------------------------
Titulo '7/7  Repositorio'

$temGit = Test-Path -LiteralPath (Join-Path $raiz '.git')

if ($Simular) {
    Passo '[simulado] git init -b main'
    Passo '[simulado] git add -A'
    Passo "[simulado] git commit -m 'chore: estrutura inicial do repositorio'"
    Passo "[simulado] gh repo create $usuario/$Nome --$(if ($Publico) { 'public' } else { 'private' }) --source . --remote origin --push"
    Write-Host ''
    Passo 'Simulacao concluida. Nada foi alterado.'
    exit 0
}

if (-not $temGit) {
    & git init -b main | Out-Null
    Passo 'Repositorio git iniciado na branch main.'
}

# Identidade local do repositorio: nao mexe na configuracao global da maquina.
$temNome = (& git config user.name) 2>$null
$temEmail = (& git config user.email) 2>$null
if ($temNome) {
    Passo "git user.name (global): $temNome"
} else {
    & git config user.name $usuario
    Passo "git user.name (local): $usuario"
}
if (-not $temEmail) {
    $sugestao = "$usuario@users.noreply.github.com"
    Aviso "git user.email nao configurado. Usando $sugestao"
    Aviso 'Se preferir seu e-mail real, troque antes com: git config user.email "voce@exemplo.com"'
    & git config user.email $sugestao
}

# .gitattributes normaliza o texto no indice: sem isto, o primeiro `git add`
# pode reescrever fim de linha e invalidar o manifesto recem-gerado.
& git config core.autocrlf false
& git config core.safecrlf warn

& git add -A
$pendentes = (& git status --porcelain)
if ($pendentes) {
    $mensagem = @"
chore: estrutura inicial do repositorio

Registra o kit editorial como projeto de engenharia: geradores
reproduziveis, salvaguardas eticas verificaveis, inventario de dados
pessoais e atestacao de integridade por SHA-256.

Conteudo editorial: 21 dias de calendario em 4 documentos.
Artes: 46 PNGs em 3 formatos, sem metadados de camera.
Site publicado: build versionado, com material restrito marcado noindex.

Salvaguardas verificadas pela CI: terminologia profissional correta
(a titular e psicanalista, nao psicologa), ausencia de promessa de cura,
prazo ou resultado, e ausencia de dado pessoal de terceiro.

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
"@
    $arquivoMensagem = Join-Path $env:TEMP 'commit-inicial-kit.txt'
    [System.IO.File]::WriteAllText($arquivoMensagem, $mensagem, (New-Object System.Text.UTF8Encoding($false)))
    & git commit --file $arquivoMensagem --quiet
    if ($LASTEXITCODE -ne 0) {
        Erro 'Falha no commit inicial.'
        exit 1
    }
    Remove-Item -LiteralPath $arquivoMensagem -Force -ErrorAction SilentlyContinue
    $hashCommit = (& git rev-parse --short HEAD).Trim()
    Passo "Commit inicial: $hashCommit"
} else {
    Passo 'Nada novo para commitar (o repositorio ja tinha o estado atual).'
}

$temRemoto = (& git remote) -contains 'origin'
if ($temRemoto) {
    Passo 'Remoto origin ja configurado. Enviando o estado atual.'
    & git push --set-upstream origin main
    if ($LASTEXITCODE -ne 0) {
        Erro 'Push recusado. Verifique permissao na conta e se o repositorio remoto ja existe.'
        exit 1
    }
} else {
    $visibilidade = if ($Publico) { '--public' } else { '--private' }
    Write-Host ''
    Write-Host "  Criando $usuario/$Nome ($(if ($Publico) { 'publico' } else { 'privado' })) e enviando."
    & $ghBin repo create "$usuario/$Nome" $visibilidade --source . --remote origin --push --description $Descricao
    if ($LASTEXITCODE -ne 0) {
        Erro 'Falha ao criar o repositorio remoto. Nada foi perdido: o commit local continua valido.'
        Write-Host '  Para tentar apenas o push em um repositorio ja criado:'
        Write-Host "    git remote add origin https://github.com/$usuario/$Nome.git"
        Write-Host '    git push --set-upstream origin main'
        exit 1
    }
}

# -----------------------------------------------------------------------------
# Fechamento
# -----------------------------------------------------------------------------
$url = "https://github.com/$usuario/$Nome"

Titulo 'PUBLICADO'
Write-Host "  Repositorio : $url"
Write-Host "  Visibilidade: $(if ($Publico) { 'publico' } else { 'privado' })"
Write-Host ''
Write-Host '  Proximos passos, no GitHub:'
Write-Host '   1. Settings > Branches > Add branch protection rule para `main`:'
Write-Host '      exigir pull request, exigir que a CI passe, exigir revisao do CODEOWNERS.'
Write-Host '      Sem isso, os portoes sao apenas sugestao.'
Write-Host '   2. Settings > Security: habilite dependabot alerts e secret scanning.'
Write-Host '   3. Confirme que "Require review from Code Owners" esta ligado —'
Write-Host '      o CODEOWNERS ja foi preenchido com o seu handle por este script.'
Write-Host ''
Write-Host '  D-02 (titular do copyright) fica resolvida por este script, que preenche'
Write-Host '  LICENSE-CODE e CITATION.cff antes de commitar. Ele nao reescreve a'
Write-Host '  propria tabela de marcadores; se o titular mudar depois, docs/roadmap.md'
Write-Host '  e docs/adr/0006 registram o nome que ficou.'
Write-Host ''
Write-Host '  Antes de tornar o repositorio publico, revise manifest/inventario-pii.json:'
Write-Host '  ele lista o nome e o telefone profissional que o material publica.'
Write-Host '  Ver docs/governanca-de-dados.md, secao "Limites conhecidos".'
Write-Host ''
Write-Host '  Lembrete de conteudo, ainda pendente no material:'
Write-Host '   - trocar #sergipe/#aracaju pela cidade da titular, se ainda nao ajustado'
Write-Host '   - definir e publicar o valor da sessao (secao 10-B do kit)'
Write-Host ''
Write-Host '  Pagina publica : https://dianacard.vercel.app'
Write-Host '  Area de trabalho: https://dianacard.vercel.app/trabalho'
exit 0
