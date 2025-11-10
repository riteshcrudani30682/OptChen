@echo off
echo ========================================
echo AI Paper Trading Bot - Quick Setup
echo ========================================
echo.

echo Step 1: Installing Python packages...
pip install requests pandas numpy ollama scikit-learn

echo.
echo Step 2: Checking Ollama installation...
ollama --version
if errorlevel 1 (
    echo.
    echo ❌ Ollama not found!
    echo Please download from: https://ollama.ai/download
    echo After installing, run: ollama pull llama3.2:3b
    pause
    exit
)

echo.
echo Step 3: Downloading AI model (this may take a few minutes)...
ollama pull llama3.2:3b

echo.
echo ✅ Setup complete!
echo.
echo To start the bot, run:
echo     python ai_paper_trading.py
echo.
pause
