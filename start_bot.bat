@echo off
echo ========================================
echo Starting AI Paper Trading Bot
echo ========================================
echo.

echo Step 1: Starting Ollama server...
start "Ollama Server" ollama serve
timeout /t 3 /nobreak >nul

echo Step 2: Waiting for Ollama to initialize...
:check_ollama
ollama list >nul 2>&1
if errorlevel 1 (
    echo Waiting for Ollama...
    timeout /t 2 /nobreak >nul
    goto check_ollama
)

echo ✅ Ollama is ready!
echo.
echo Step 3: Starting trading bot...
python ai_paper_trading.py

echo.
echo Bot stopped. Press any key to exit...
pause >nul
