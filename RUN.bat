@echo off
cd /d "%~dp0"
python -m venv .venv || py -m venv .venv
.venv\Scripts\python -m pip install -q -r requirements.txt
.venv\Scripts\python run_all.py
pause
