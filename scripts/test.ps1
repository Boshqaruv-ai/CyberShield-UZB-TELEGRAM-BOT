# CyberShield UZ — testlarni ishga tushirish
Set-Location $PSScriptRoot\..
$pytest = Get-Command pytest -ErrorAction SilentlyContinue
if ($pytest) {
    pytest tests/ -v
} else {
    if (Test-Path tests) {
        python -m pytest tests/ -v
    } else {
        Write-Host "tests/ papkasi yo'q. Pytest: pip install pytest"
    }
}
