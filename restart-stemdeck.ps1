$ErrorActionPreference='SilentlyContinue'
cd C:\Users\diedu\stemdeck

# matar server viejo
$pids = netstat -ano | Select-String ':8000.*LISTENING' | ForEach-Object { ($_ -split '\s+')[-1] } | Sort-Object -Unique
foreach ($pid in $pids) {
    if ($pid -match '^\d+$') {
        Stop-Process -Id $pid -Force
        Write-Host "killed $pid"
    }
}
Start-Sleep -Seconds 3

# verificar puerto libre
$still = netstat -ano | Select-String ':8000.*LISTENING'
if ($still) {
    Write-Host "PORT BUSY" -ForegroundColor Red
    exit 1
}

# relanzar con nuevo modelo
$env:STEMDECK_DEMUCS_MODEL = 'repro_mdx_a_time_only'
$env:STEMDECK_PERSIST_LIBRARY = '1'
Start-Process -FilePath 'C:\Users\diedu\stemdeck-venv\Scripts\uvicorn.exe' -ArgumentList 'app.main:app','--host','0.0.0.0','--port','8000' -WindowStyle Hidden

Start-Sleep -Seconds 6

# verificar
try {
    $r = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health' -Method Get
    Write-Host "OK server up: model=$($r.demucs_model) pid=$($r.pid)" -ForegroundColor Green
} catch {
    Write-Host "FAIL server not responding" -ForegroundColor Red
}
