@echo off
cd /d "%~dp0"
set "PY=python"
if exist "D:\anaconda\python.exe" set "PY=D:\anaconda\python.exe"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"
"%PY%" launch.py
pause
