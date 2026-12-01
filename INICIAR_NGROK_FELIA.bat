@echo off
chcp 65001 >nul
title FELIA - Tunel ngrok (Puerto 5174)
echo =========================================
echo FELIA - Acceso remoto via ngrok
echo =========================================
echo.
echo Asegurate de tener corriendo:
echo   1. INICIAR_BACKEND_FELIA.bat (puerto 8011)
echo   2. INICIAR_FRONTEND_FELIA.bat (puerto 5174)
echo.
echo Exponiendo frontend + /api proxy en un solo tunel...
ngrok http 5174
pause
