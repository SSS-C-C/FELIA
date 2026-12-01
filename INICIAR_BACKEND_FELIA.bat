@echo off
chcp 65001 >nul
title FELIA BACKEND - PUERTO 8011
cd /d "%~dp0backend"
echo =========================================
echo FELIA - Backend correcto / Puerto 8011
echo =========================================
echo.
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8011
) else (
  py -m uvicorn app.main:app --host 127.0.0.1 --port 8011
)
echo.
echo Si falta un modulo, ejecuta en esta carpeta: py -m pip install -r requirements.txt
pause
