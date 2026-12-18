@echo off
cd /d "%~dp0"
echo Creating Python virtual environment...
py -m venv .venv
call .venv\Scripts\activate
echo Installing chatbot packages...
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo Installation complete. Edit .env to add your OpenAI API key if desired.
pause
