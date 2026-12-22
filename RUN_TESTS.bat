@echo off
cd /d "%~dp0"
py -m pip install -r requirements-dev.txt
py -m pytest -q test_database.py
pause
