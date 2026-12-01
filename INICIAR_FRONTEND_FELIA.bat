@echo off
chcp 65001 >nul
title FELIA FRONTEND - PUERTO 5174
cd /d "%~dp0frontend"
echo =========================================
echo FELIA - Interfaz correcta / Puerto 5174
echo =========================================
echo.
if not exist "node_modules" (
  echo Instalando dependencias de frontend...
  call npm install
  if errorlevel 1 goto :failure
)
call npm run dev -- --host 127.0.0.1 --port 5174 --strictPort
:failure
pause
