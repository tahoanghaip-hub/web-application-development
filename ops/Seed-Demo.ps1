# Starts the dedicated QA project (Mailpit, own volume) and seeds demo data. Safe to re-run.
# Local secrets live in the git-ignored .env.demo. -Reset deletes this QA project and its volume.
param([switch]$Reset)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$project = 'novelstudio-qa-demo'
$envFile = Join-Path $root '.env.demo'

function NewSecret {
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    [BitConverter]::ToString($bytes).Replace('-', '').ToLowerInvariant()
}

if (-not [IO.File]::Exists($envFile)) {
    $lines = @(
        'GATEWAY_BIND=127.0.0.1', 'GATEWAY_PORT=18083', 'MAILPIT_PORT=28083', 'COOKIE_SECURE=false',
        'SMTP_HOST=mailpit', 'SMTP_PORT=1025', 'SMTP_SECURITY=plain', 'SMTP_FROM=demo@example.test',
        'SMTP_USERNAME=', 'SMTP_PASSWORD=')
    foreach ($key in 'POSTGRES_PASSWORD', 'IDENTITY_DB_PASSWORD', 'STUDIO_DB_PASSWORD', 'VERIFICATION_HMAC_KEY',
                     'DEMO_PASSWORD_1', 'DEMO_PASSWORD_2', 'DEMO_PASSWORD_3', 'DEMO_ADMIN_PASSWORD') {
        $lines += "$key=$(NewSecret)"
    }
    [IO.File]::WriteAllLines($envFile, $lines)
    Write-Output 'Created .env.demo (git-ignored) with fresh secrets.'
} else {
    $existing = [IO.File]::ReadAllLines($envFile)
    if (-not ($existing -match '^DEMO_ADMIN_PASSWORD=.+$')) {
        $existing += "DEMO_ADMIN_PASSWORD=$(NewSecret)"
        [IO.File]::WriteAllLines($envFile, $existing)
        Write-Output 'Added DEMO_ADMIN_PASSWORD to .env.demo (git-ignored).'
    }
}

# The file must win over variables left in this shell.
foreach ($line in Get-Content $envFile) {
    if ($line -match '^([A-Z0-9_]+)=') { Remove-Item "Env:$($Matches[1])" -ErrorAction SilentlyContinue }
}
Remove-Item Env:TEST_URL, Env:MAILPIT_URL, Env:DEMO_PROJECT -ErrorAction SilentlyContinue

Set-Location $root
if ($Reset) {
    docker compose --env-file $envFile --profile mailpit -p $project down -v
    return
}
docker compose --env-file $envFile --profile mailpit -p $project up -d --build --wait
if ($LASTEXITCODE) { throw 'Compose failed.' }
py tests/seed_demo.py
if ($LASTEXITCODE) { throw 'Seed failed.' }
