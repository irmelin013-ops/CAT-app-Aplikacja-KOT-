# Składa paczkę MSIX KOTA z gotowego folderu PyInstallera (dist\KOT).
# Uruchamiane przez GitHub Actions (.github/workflows/msix.yml) albo ręcznie na Windowsie z Windows SDK:
#   pyinstaller --noconsole --onedir --name KOT --icon zasoby\ikona.ico --add-data "zasoby;zasoby" kot.py
#   .\msix\zbuduj_msix.ps1 -IdentityName "..." -Publisher "CN=..." -PublisherDisplayName "..."
param(
    [Parameter(Mandatory = $true)] [string]$IdentityName,
    [Parameter(Mandatory = $true)] [string]$Publisher,
    [Parameter(Mandatory = $true)] [string]$PublisherDisplayName,
    [string]$DisplayName = "KOT",
    [string]$Version = "1.0.0.0"
)
$ErrorActionPreference = "Stop"

if ($Version -notmatch '^\d+\.\d+\.\d+\.0$') {
    throw "Wersja musi mieć postać X.Y.Z.0, np. 1.0.0.0 (Microsoft Store wymaga zera na końcu)."
}
if ($Publisher -notmatch '^CN=') {
    throw "Publisher musi zaczynać się od CN= (skopiuj go dokładnie ze strony Product identity w Partner Center)."
}

$root   = Split-Path -Parent $PSScriptRoot
$dist   = Join-Path $root "dist\KOT"
$layout = Join-Path $root "out\layout"
$out    = Join-Path $root "out\KOT.msix"

if (-not (Test-Path (Join-Path $dist "KOT.exe"))) {
    throw "Brak $dist\KOT.exe. Najpierw zbuduj KOTA PyInstallerem w trybie --onedir."
}

Remove-Item (Join-Path $root "out") -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $layout | Out-Null
Copy-Item (Join-Path $dist "*") $layout -Recurse
Copy-Item (Join-Path $PSScriptRoot "Assets") (Join-Path $layout "Assets") -Recurse

function Bezpieczny([string]$tekst) { [System.Security.SecurityElement]::Escape($tekst) }

$manifest = [System.IO.File]::ReadAllText((Join-Path $PSScriptRoot "AppxManifest.template.xml"), [System.Text.Encoding]::UTF8)
$manifest = $manifest.Replace("__IDENTITY_NAME__", (Bezpieczny $IdentityName))
$manifest = $manifest.Replace("__PUBLISHER_DISPLAY_NAME__", (Bezpieczny $PublisherDisplayName))
$manifest = $manifest.Replace("__PUBLISHER__", (Bezpieczny $Publisher))
$manifest = $manifest.Replace("__DISPLAY_NAME__", (Bezpieczny $DisplayName))
$manifest = $manifest.Replace("__VERSION__", $Version)
if ($manifest -match '__[A-Z_]+__') { throw "W manifeście zostało niewypełnione pole: $($Matches[0])" }
[System.IO.File]::WriteAllText((Join-Path $layout "AppxManifest.xml"), $manifest, (New-Object System.Text.UTF8Encoding $false))

$makeappx = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\*\x64\makeappx.exe" -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1
if (-not $makeappx) { throw "Nie znalazłem makeappx.exe. Zainstaluj Windows SDK albo buduj przez GitHub Actions." }

& $makeappx.FullName pack /o /d $layout /p $out
if ($LASTEXITCODE -ne 0) { throw "makeappx zakończył się błędem $LASTEXITCODE." }
Write-Host "Gotowe: $out"
