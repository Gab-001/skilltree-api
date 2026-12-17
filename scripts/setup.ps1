$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$envPath = Join-Path $root ".env"

function New-SecureHex {
    param(
        [int]$Length
    )

    $bytes = New-Object byte[] $Length
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()

    try {
        $rng.GetBytes($bytes)
        return ([System.BitConverter]::ToString($bytes)).Replace("-", "").ToLowerInvariant()
    }
    finally {
        $rng.Dispose()
    }
}

Write-Host "=== SKILLTREE API - SETUP ===" -ForegroundColor Cyan

if (Test-Path $envPath) {
    Write-Host "[INFO] El archivo .env ya existe."
    Write-Host "[INFO] No se modificaron las credenciales existentes."
    exit 0
}

$dbPassword = New-SecureHex -Length 24
$jwtSecret = New-SecureHex -Length 48

$content = @"
# Configuracion generada automaticamente para SkillTree

POSTGRES_DB=skilltree
POSTGRES_USER=skilltree_user
POSTGRES_PASSWORD=$dbPassword

JWT_SECRET_KEY=$jwtSecret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

DATABASE_URL=postgresql+psycopg://skilltree_user:${dbPassword}@localhost:5432/skilltree
"@

[System.IO.File]::WriteAllText(
    $envPath,
    $content,
    (New-Object System.Text.UTF8Encoding($false))
)

Write-Host "[OK] Archivo .env generado." -ForegroundColor Green
Write-Host "[OK] Credenciales seguras generadas." -ForegroundColor Green
Write-Host ""
Write-Host "Siguiente paso:"
Write-Host "docker compose up -d --build"
