@echo off
cd /d "%~dp0"
if not exist .env (copy .env.example .env & notepad .env)
if not exist .venv py -m venv .venv
.venv\Scripts\python -m pip install -q -r requirements.txt
.venv\Scripts\python -m app.main
pause
