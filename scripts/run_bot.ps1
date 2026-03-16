# CyberShield UZ — botni ishga tushirish
# .env fayli loyiha ildizida bo'lishi kerak.
Set-Location $PSScriptRoot\..
if (-not (Test-Path .env)) {
    Write-Error ".env topilmadi. .env.example dan nusxa oling va API_TOKEN, ADMIN_ID ni to'ldiring."
    exit 1
}
python -c "from dotenv import load_dotenv; load_dotenv(); import os; assert os.getenv('API_TOKEN'), 'API_TOKEN .env da bo\'lishi kerak'; assert os.getenv('ADMIN_ID'), 'ADMIN_ID .env da bo\'lishi kerak'"
if ($LASTEXITCODE -ne 0) { exit 1 }
python bot.py
