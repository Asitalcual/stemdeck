<#
.SYNOPSIS
  StemDeck Remote Access Helper
.DESCRIPTION
  Starts the StemDeck server and exposes it via ngrok, Cloudflare Tunnel, or LAN.
.PARAMETER Tool
  Exposure method: ngrok, cloudflare, or lan. Default: ngrok.
#>
param(
    [ValidateSet('ngrok', 'cloudflare', 'lan')]
    [string]$Tool = 'ngrok'
)

$ErrorActionPreference = 'Stop'

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " StemDeck Remote Access" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$stemdeckDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $stemdeckDir

Write-Host "[1/3] Starting StemDeck server..." -ForegroundColor Yellow

# Start the server as a background job
$job = Start-Job -ScriptBlock {
    Set-Location $using:stemdeckDir
    python -m app.main
}

# Wait for server to respond
$maxWait = 30
$waited = 0
$serverReady = $false
while ($waited -lt $maxWait) {
    Start-Sleep -Seconds 2
    $waited += 2
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 2
        if ($response.StatusCode -eq 200) {
            $serverReady = $true
            break
        }
    } catch {
        # Server not ready yet
    }
}

if (-not $serverReady) {
    Write-Host "ERROR: Server did not start within $maxWait seconds." -ForegroundColor Red
    Write-Host "Check the server logs for errors." -ForegroundColor Red
    Stop-Job $job
    Remove-Job $job
    pause
    exit 1
}

Write-Host "[2/3] Server is running!" -ForegroundColor Green
Write-Host ""

# Get local IP for LAN option
$localIp = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" -and $_.InterfaceAlias -notlike "*Tailscale*" } | Select-Object -First 1).IPAddress

if ($Tool -eq 'lan') {
    Write-Host "[3/3] Local Access (LAN)" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Share this URL with users on the same WiFi:" -ForegroundColor Cyan
    Write-Host "  http://$localIp`:8000/?ui=mobile" -ForegroundColor White
    Write-Host ""
    Write-Host "Press Ctrl+C to stop the server." -ForegroundColor Gray
    Wait-Job $job
    exit 0
}

Write-Host "[3/3] Exposing via $Tool..." -ForegroundColor Yellow
Write-Host ""
Write-Host "IMPORTANT: Keep this window open while sharing." -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop." -ForegroundColor Gray
Write-Host ""

if ($Tool -eq 'ngrok') {
    Write-Host "Starting ngrok tunnel..." -ForegroundColor Cyan
    $ngrokProcess = Start-Process -FilePath "ngrok" -ArgumentList "http", "8000" -PassThru -NoNewWindow
    try {
        while (-not $ngrokProcess.HasExited) {
            Start-Sleep -Seconds 1
        }
    } catch {
        # User pressed Ctrl+C
    }
    Stop-Process -Id $ngrokProcess.Id -Force -ErrorAction SilentlyContinue
} elseif ($Tool -eq 'cloudflare') {
    Write-Host "Starting Cloudflare Tunnel..." -ForegroundColor Cyan
    $cfProcess = Start-Process -FilePath "cloudflared" -ArgumentList "tunnel", "--url", "http://localhost:8000" -PassThru -NoNewWindow
    try {
        while (-not $cfProcess.HasExited) {
            Start-Sleep -Seconds 1
        }
    } catch {
        # User pressed Ctrl+C
    }
    Stop-Process -Id $cfProcess.Id -Force -ErrorAction SilentlyContinue
}

# Cleanup
Write-Host ""
Write-Host "Stopping StemDeck server..." -ForegroundColor Yellow
Stop-Job $job
Remove-Job $job
Write-Host "Done." -ForegroundColor Green
