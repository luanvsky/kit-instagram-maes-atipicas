# =============================================================================
# scripts\verificar-tudo.ps1 — executa todos os portões de qualidade no Windows
# =============================================================================
# Equivalente a `make tudo`, para quem não tem `make` instalado. A ordem dos
# portões não é arbitrária:
#
#   0. fim de linha   — se falhar, o portão 3 reprova por motivo que não é
#                       editorial, e isso custa tempo de investigação.
#   1. conteúdo       — as salvaguardas éticas. É o portão que não pode falhar
#                       nunca, então é o segundo a ser perguntado.
#   2. dados pessoais — o inventário precisa continuar fechado e conhecido.
#   3. integridade    — todo artefato publicado é byte a byte o aprovado.
#
# Depois os controles de engenharia: análise estática (que inclui a conferência
# de formatação do `ruff format`, exigida pela CI), e a suíte de testes.
#
# Este script não altera nada: todos os comandos são de leitura e de conferência.
# Use `-Rapido` para pular a suíte de testes enquanto itera em conteúdo.
#
# Uso:
#     powershell -ExecutionPolicy Bypass -File scripts\verificar-tudo.ps1
#     powershell -ExecutionPolicy Bypass -File scripts\verificar-tudo.ps1 -Rapido
#     powershell -ExecutionPolicy Bypass -File scripts\verificar-tudo.ps1 -Relatorio
# -----------------------------------------------------------------------------

[CmdletBinding()]
param(
    [switch]$Rapido,
    [switch]$Relatorio
)

$ErrorActionPreference = 'Continue'

# Saída em UTF-8: sem isso, os acentos e as setas da saída dos verificadores
# chegam corrompidos ao console, e a pessoa que lê o relatório não sabe se a
# corrupção é do texto ou da leitura.
try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    $OutputEncoding = [System.Text.Encoding]::UTF8
} catch {
    # Console redirecionado (CI, pipe): não é erro.
}
$env:PYTHONIOENCODING = 'utf-8'

$raiz = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $raiz

$python = if ($env:PYTHON) { $env:PYTHON } elseif (Get-Command python -ErrorAction SilentlyContinue) { 'python' } else { 'py' }

$linha = '=' * 78
Write-Host $linha
Write-Host 'VERIFICACAO COMPLETA — kit Instagram, maes atipicas'
Write-Host $linha
Write-Host 'Raiz    : ' $raiz
Write-Host 'Python  : ' (& $python -V 2>&1)
Write-Host ''

# Cada item: nome, argumentos e descricao do que ele protege. A numeracao e
# calculada a partir da lista — com `-Rapido` o total muda, e rotulo escrito a
# mao envelhece mal.
$portoes = @(
    @{
        Nome    = 'fim de linha'
        Args    = @('scripts/normalizar_eol.py')
        Protege = 'garante que o hash de cada arquivo e comparavel entre Linux e Windows'
    },
    @{
        Nome    = 'conteudo'
        Args    = @('scripts/verificar_conteudo.py')
        Protege = 'terminologia profissional correta e ausencia de promessa de cura ou prazo'
    },
    @{
        Nome    = 'dados pessoais'
        Args    = @('scripts/verificar_pii.py')
        Protege = 'nenhum dado pessoal novo entra sem ser visto e registrado'
    },
    @{
        Nome    = 'integridade'
        Args    = @('scripts/gerar_manifesto.py', '--verificar')
        Protege = 'todo artefato publicado e byte a byte o artefato aprovado'
    },
    @{
        Nome    = 'analise estatica'
        Args    = @('-m', 'ruff', 'check', '.')
        Protege = 'defeitos de codigo que a suite de testes ainda nao cobre'
    },
    @{
        Nome    = 'formatacao'
        Args    = @('-m', 'ruff', 'format', '--check', '.')
        Protege = 'o estilo nao vira ruido nos diffs; a CI exige exatamente este comando'
    }
)

if (-not $Rapido) {
    $portoes += @{
        Nome    = 'testes'
        Args    = @('-m', 'pytest', '-q')
        Protege = 'as salvaguardas continuam disparando, e as negacoes legitimas continuam passando'
    }
}

$resultados = @()
$indice = 1

foreach ($portao in $portoes) {
    $rotulo = "$indice/$($portoes.Count)  $($portao.Nome)"
    Write-Host $linha
    Write-Host $rotulo.ToUpper()
    Write-Host (' ' * 6) $portao.Protege
    Write-Host $linha

    $relogio = [System.Diagnostics.Stopwatch]::StartNew()
    & $python @($portao.Args)
    $codigo = $LASTEXITCODE
    $relogio.Stop()
    $indice++

    $estado = if ($codigo -eq 0) { 'OK' } else { "FALHOU (codigo $codigo)" }
    $resultados += [pscustomobject]@{
        Portao   = $rotulo
        Estado   = $estado
        Segundos = [math]::Round($relogio.Elapsed.TotalSeconds, 1)
        Codigo   = $codigo
    }
    Write-Host ''
}

Write-Host $linha
Write-Host 'RESUMO'
Write-Host $linha
$resultados | Format-Table -AutoSize | Out-String -Width 200 | Write-Host

$falhas = @($resultados | Where-Object { $_.Codigo -ne 0 })

if ($Relatorio) {
    $caminho = Join-Path $raiz 'verificacao.json'
    $resultados | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $caminho -Encoding UTF8
    Write-Host "Relatorio gravado em: $caminho"
}

if ($falhas.Count -gt 0) {
    Write-Host "$($falhas.Count) de $($resultados.Count) verificacoes falharam." -ForegroundColor Red
    Write-Host ''
    Write-Host 'O que fazer, por portao reprovado:'
    Write-Host '  fim de linha  -> python scripts/normalizar_eol.py --aplicar'
    Write-Host '  conteudo      -> o texto usa terminologia proibida ou promete resultado. Corrija o TEXTO, nunca a regra.'
    Write-Host '  dados         -> se o dado novo e legitimo e ja era conhecido, registre com --atualizar e explique no commit.'
    Write-Host '  integridade   -> descobriu por que o arquivo mudou ANTES de regerar. Regerar sem investigar apaga a evidencia.'
    Write-Host '  analise       -> veja a saida acima.'
    Write-Host '  formatacao    -> python -m ruff format .  (a formatacao e do ruff, nao uma preferencia pessoal)'
    Write-Host '  testes        -> veja a saida acima; se a salvaguarda disparou, corrija o TEXTO, nunca a regra.'
    exit 1
}

Write-Host "Todas as $($resultados.Count) verificacoes passaram." -ForegroundColor Green
exit 0
