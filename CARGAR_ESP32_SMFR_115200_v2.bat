@echo off
setlocal EnableExtensions

title SMFR - Carga ESP32-CAM a 115200

echo ============================================================
echo   SMFR - CARGA ESP32-CAM
echo   Velocidad de carga: 115200 baud
echo ============================================================
echo.

set "PORT=COM9"
set "ESPTOOL=%LOCALAPPDATA%\Arduino15\packages\esp32\tools\esptool_py\5.3.1\esptool.exe"
set "ESP32_CORE=%LOCALAPPDATA%\Arduino15\packages\esp32\hardware\esp32\3.3.11"
set "BUILD_ROOT=%LOCALAPPDATA%\arduino\sketches"
set "APPBIN="
set "BUILD_DIR="

REM Busca recursivamente el binario generado por Arduino IDE.
for /f "delims=" %%F in ('dir /s /b /a-d "%BUILD_ROOT%\smfr_camera_http.ino.bin" 2^>nul') do set "APPBIN=%%F"

if not defined APPBIN (
    echo ERROR: No encontre smfr_camera_http.ino.bin.
    echo.
    echo Haz esto:
    echo   1. Abre smfr_camera_http.ino en Arduino IDE.
    echo   2. Pulsa VERIFICAR.
    echo   3. Espera a que termine de compilar.
    echo   4. Ejecuta nuevamente este archivo BAT.
    echo.
    pause
    exit /b 1
)

for %%D in ("%APPBIN%") do set "BUILD_DIR=%%~dpD"

if not exist "%ESPTOOL%" (
    echo ERROR: No se encontro esptool:
    echo %ESPTOOL%
    echo.
    pause
    exit /b 1
)

if not exist "%BUILD_DIR%smfr_camera_http.ino.bootloader.bin" (
    echo ERROR: Falta el bootloader compilado en:
    echo %BUILD_DIR%
    echo.
    echo Vuelve a pulsar VERIFICAR en Arduino IDE.
    pause
    exit /b 1
)

if not exist "%BUILD_DIR%smfr_camera_http.ino.partitions.bin" (
    echo ERROR: Falta el archivo de particiones compilado.
    pause
    exit /b 1
)

if not exist "%BUILD_DIR%smfr_camera_http.ino.bin" (
    echo ERROR: Falta el firmware compilado.
    pause
    exit /b 1
)

echo Puerto: %PORT%
echo Binarios: %BUILD_DIR%
echo.
echo IMPORTANTE:
echo   - Cierra el Monitor Serie.
echo   - Deja la ESP32-CAM conectada.
echo.
pause

"%ESPTOOL%" --chip esp32 --port "%PORT%" --baud 115200 --before default-reset --after hard-reset write-flash -z --flash-mode keep --flash-freq keep --flash-size keep ^
0x1000 "%BUILD_DIR%smfr_camera_http.ino.bootloader.bin" ^
0x8000 "%BUILD_DIR%smfr_camera_http.ino.partitions.bin" ^
0xe000 "%ESP32_CORE%\tools\partitions\boot_app0.bin" ^
0x10000 "%BUILD_DIR%smfr_camera_http.ino.bin"

if errorlevel 1 (
    echo.
    echo ============================================================
    echo ERROR: La carga no termino correctamente.
    echo Copia el mensaje de esta ventana y pasamelo.
    echo ============================================================
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   CARGA COMPLETADA CORRECTAMENTE
echo ============================================================
echo.
echo Ya puedes abrir el Monitor Serie a 115200 baud.
pause

endlocal
