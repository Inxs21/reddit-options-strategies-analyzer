@echo off
echo Setting up Reddit Options Strategy Analyzer...
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Install Python 3.11+ from https://python.org
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt

echo.
if not exist .env (
    copy .env.example .env
    echo Created .env — add your FREE Gemini API key before running!
    echo.
    echo  Only ONE key needed - Google Gemini ^(free, no credit card^):
    echo  https://aistudio.google.com/app/apikey
    echo  - Sign in with Google
    echo  - Click "Create API key"
    echo  - Paste it into the .env file
    echo.
    notepad .env
) else (
    echo .env already exists.
)

echo.
echo Setup complete! No Reddit registration needed.
echo.
echo Usage:
echo   python main.py scan                    -- scan hot posts
echo   python main.py scan --sort top -v      -- top posts, full detail
echo   python main.py search "wheel strategy"
echo   python main.py view --confidence high
echo.
pause
