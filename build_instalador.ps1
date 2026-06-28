# Genera el ejecutable y el instalador de Windows para Renombrador de Archivos.
# Uso: .\build_instalador.ps1

$ErrorActionPreference = "Stop"
$Raiz = $PSScriptRoot

Write-Host ""
Write-Host "=== Renombrador de Archivos - Crear instalador ===" -ForegroundColor Cyan
Write-Host ""

Set-Location $Raiz

# 1. Comprobar Python
Write-Host "[1/4] Comprobando Python..." -ForegroundColor Yellow
python --version | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python no esta instalado o no esta en el PATH." -ForegroundColor Red
    exit 1
}

# 2. Instalar PyInstaller
Write-Host "[2/4] Instalando PyInstaller..." -ForegroundColor Yellow
python -m pip install -r requirements-build.txt --quiet --disable-pip-version-check
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: No se pudo instalar PyInstaller." -ForegroundColor Red
    exit 1
}

# 3. Generar ejecutable
Write-Host "[3/4] Generando RenombradorArchivos.exe (puede tardar un minuto)..." -ForegroundColor Yellow
python -m PyInstaller renombrador.spec --noconfirm --clean
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: PyInstaller fallo al crear el ejecutable." -ForegroundColor Red
    exit 1
}

$ExePath = Join-Path $Raiz "dist\RenombradorArchivos.exe"
if (-not (Test-Path $ExePath)) {
    Write-Host "ERROR: No se encontro el ejecutable en dist\RenombradorArchivos.exe" -ForegroundColor Red
    exit 1
}

Write-Host "      Ejecutable creado: $ExePath" -ForegroundColor Green

# 4. Generar instalador con Inno Setup (si esta instalado)
Write-Host "[4/4] Buscando Inno Setup para crear el instalador..." -ForegroundColor Yellow

$RutasInno = @(
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
)

$Iscc = $null
foreach ($ruta in $RutasInno) {
    if (Test-Path $ruta) {
        $Iscc = $ruta
        break
    }
}

if ($Iscc) {
    $Iss = Join-Path $Raiz "installer.iss"
    & $Iscc $Iss
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Inno Setup fallo al compilar installer.iss" -ForegroundColor Red
        exit 1
    }

    $SetupPath = Join-Path $Raiz "installer_salida\RenombradorArchivos_Setup.exe"
    Write-Host ""
    Write-Host "=== LISTO ===" -ForegroundColor Green
    Write-Host "Instalador creado:" -ForegroundColor Green
    Write-Host "  $SetupPath" -ForegroundColor White
    Write-Host ""
    Write-Host "Distribuye ese archivo .exe a quien quiera instalar la app en su PC." -ForegroundColor Cyan
}
else {
    Write-Host ""
    Write-Host "Inno Setup no esta instalado." -ForegroundColor Yellow
    Write-Host "Ya tienes el ejecutable portable en:" -ForegroundColor Yellow
    Write-Host "  $ExePath" -ForegroundColor White
    Write-Host ""
    Write-Host "Para crear el instalador completo (.Setup.exe):" -ForegroundColor Cyan
    Write-Host "  1. Descarga Inno Setup 6: https://jrsoftware.org/isdl.php" -ForegroundColor White
    Write-Host "  2. Instalalo y vuelve a ejecutar: .\build_instalador.ps1" -ForegroundColor White
}

Write-Host ""
