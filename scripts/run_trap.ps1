# CyberShield UZ — tuzoq havola backend ni ishga tushirish
Set-Location $PSScriptRoot\..
if (Test-Path "trap_server\app.py") {
    uvicorn trap_server.app:app --reload --host 0.0.0.0 --port 8080
} else {
    Write-Host "trap_server topilmadi."
    exit 1
}
