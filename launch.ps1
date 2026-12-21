<#
Start Dahab AI (database + backend + frontend) with Docker.
  .\launch.ps1           start everything (Ctrl+C stops it)
  .\launch.ps1 -Seed     also reset and seed the demo account and debts
  .\launch.ps1 -Down     stop and remove the containers (data is kept)
#>
param([switch]$Seed, [switch]$Down)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { throw 'Docker is not installed.' }
docker compose version *> $null
if ($LASTEXITCODE -ne 0) { throw 'Docker Compose v2 is required.' }

if ($Down) { docker compose down; exit $LASTEXITCODE }

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host 'Created .env from .env.example. Set LLM_API_KEY and LLM_MODEL in it to enable the AI advisor.'
}
if (-not (Test-Path frontend/.env) -and (Test-Path frontend/.env.example)) {
    Copy-Item frontend/.env.example frontend/.env
}

# The container's database port is only for tools on this machine; move it if 5432 is taken.
function Test-PortBusy($port) {
    [bool](Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue)
}
if (-not $env:DB_PORT -and (Test-PortBusy 5432)) {
    $port = 5433
    while (Test-PortBusy $port) { $port++ }
    $env:DB_PORT = "$port"
    Write-Host "Port 5432 is in use, publishing the database on $port instead."
}

if ($Seed) {
    docker compose up -d --build db backend
    Write-Host 'Waiting for the backend...'
    do {
        Start-Sleep -Seconds 2
        docker compose exec -T backend python -c 'import app.main' *> $null
    } while ($LASTEXITCODE -ne 0)
    docker compose exec -T backend python -m app.seed.run_seed
}

Write-Host @'

  App:     http://localhost:5173
  API:     http://localhost:8000/docs
  Demo:    demo@debtsolver.dev / demo1234 (run with -Seed to create it)

'@
docker compose up --build
