# .\launch.ps1          start the app in the background
# .\launch.ps1 -Seed    start it and create the demo account
# .\launch.ps1 -Down    stop it
param([switch]$Seed, [switch]$Down)
Set-Location $PSScriptRoot

if ($Down) { docker compose down; exit }
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host 'Created .env - add LLM_API_KEY and LLM_MODEL to it.'
}

docker compose up -d --build --wait backend frontend
if ($LASTEXITCODE -ne 0) { exit 1 }
if ($Seed) { docker compose exec -T backend python -m app.seed.run_seed }

Write-Host ''
Write-Host 'App:  http://localhost:5173'
Write-Host 'API:  http://localhost:8000/docs'
Write-Host 'Logs: docker compose logs -f'
