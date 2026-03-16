# CyberShield UZ — Python lint va format
Set-Location $PSScriptRoot\..
$ruff = Get-Command ruff -ErrorAction SilentlyContinue
if ($ruff) {
    ruff check .
    ruff format --check .
} else {
    python -m py_compile bot.py 2>$null
    if ($LASTEXITCODE -ne 0) { python -m py_compile bot.py }
    Write-Host "Ruff o'rnatilmagan. O'rnatish: pip install ruff"
}
