# CyberShield UZ — dependency va secret tekshiruvi
Set-Location $PSScriptRoot\..
Write-Host "=== pip audit ==="
python -m pip audit 2>$null
if ($LASTEXITCODE -ne 0) { pip audit 2>$null }
Write-Host "`n=== Repo ichida secret qidirish (API_TOKEN, ADMIN_ID, password) ==="
$patterns = @("API_TOKEN\s*=\s*['\"]", "ADMIN_ID\s*=\s*\d+", "password\s*=\s*['\"]")
$found = $false
Get-ChildItem -Path . -Include *.py,*.env -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch "\\.git|__pycache__|\.env$" } | ForEach-Object {
    $c = Get-Content $_.FullName -Raw -ErrorAction SilentlyContinue
    foreach ($p in $patterns) {
        if ($c -match $p) { Write-Host "Ehtiyot: $($_.FullName)"; $found = $true }
    }
}
if (-not $found) { Write-Host "Shubhali pattern topilmadi (kodda token/parol bo'lmasin)." }
