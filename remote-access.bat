@echo off
REM StemDeck Remote Access Helper
REM Usage: remote-access.bat [ngrok|cloudflare|lan]
REM Default: ngrok

setlocal

set TOOL=%~1
if "%TOOL%"=="" set TOOL=ngrok

echo ========================================
echo StemDeck Remote Access
echo ========================================
echo.
echo Starting server on port 8000...
echo.

REM Start the StemDeck server in the background
cd /d %~dp0..
start "StemDeck Server" /B python -m app.main

REM Wait for server to start
echo Waiting for server to start...
timeout /t 5 /nobreak >nul

REM Check if server is running
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ERROR: Server did not start. Check the server window for errors.
    pause
    exit /b 1
)

echo Server is running!
echo.

if "%TOOL%"=="ngrok" goto ngrok
if "%TOOL%"=="cloudflare" goto cloudflare
if "%TOOL%"=="lan" goto lan

echo Usage: remote-access.bat [ngrok|cloudflare|lan]
echo   ngrok       - Expose via ngrok (requires ngrok installed)
echo   cloudflare  - Expose via Cloudflare Tunnel (requires cloudflared)
echo   lan         - Share local IP (users must be on same WiFi)
goto end

:ngrok
echo Exposing via ngrok...
echo.
echo Your public URL will appear below.
echo Share this URL with anyone you want to connect.
echo.
echo IMPORTANT: Keep this window open while sharing.
echo Press Ctrl+C to stop.
echo.

ngrok http 8000
goto end

:cloudflare
echo Exposing via Cloudflare Tunnel...
echo.
echo Your public URL will appear below.
echo Share this URL with anyone you want to connect.
echo.
echo IMPORTANT: Keep this window open while sharing.
echo Press Ctrl+C to stop.
echo.

cloudflared tunnel --url http://localhost:8000
goto end

:lan
echo.
echo Local access options:
echo.
echo 1. Same WiFi: http://%COMPUTERNAME%:8000/?ui=mobile
echo 2. Same WiFi (IP): http://%COMPUTERNAME%:8000/?ui=mobile
echo.
echo To find your IP, run: ipconfig
echo Look for "IPv4 Address" under your WiFi adapter.
echo.
echo IMPORTANT: Users must be on the same WiFi network.
echo Press any key to exit...
pause >nul
goto end

:end
endlocal
