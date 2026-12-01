@echo off
chcp 65001 >nul
title FELIA - Inicio completo con ngrok
cd /d "%~dp0"
echo =========================================
echo FELIA - Iniciando Backend, Frontend y ngrok
echo =========================================
echo.

start "FELIA BACKEND" cmd /k "%~dp0INICIAR_BACKEND_FELIA.bat"
start "FELIA FRONTEND" cmd /k "%~dp0INICIAR_FRONTEND_FELIA.bat"

echo Esperando a que arranquen los servicios...
timeout /t 4 /nobreak >nul

echo.
echo Abriendo tunel ngrok en http://127.0.0.1:5174 ...
echo (Comparte la URL https://....ngrok-free.app con otras computadoras)
echo.
ngrok http 5174
pause
