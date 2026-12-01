# SMFR — interfaz responsiva, ROI y vista previa

## Cambios
- Capturas ANTES y DESPUÉS en columnas en escritorio; apiladas en móvil.
- Comparación de resultados por columnas, con tres imágenes por captura.
- Vista previa por capturas JPEG repetidas (aprox. una solicitud cada 900 ms + tiempo de transferencia). No es streaming MJPEG ni video de alta tasa de cuadros. Usa el endpoint existente `/api/device/capture` y no requiere modificar el firmware.
- ROI rectangular por arrastre sobre la fotografía ANTES. Se usan las mismas coordenadas de píxeles para ambas imágenes. Requiere mantener cámara/superficie alineadas.
- Configuración realmente usada incluida en respuesta de comparación.

## Prueba
1. Configura `SMFR_ESP32_HOST` en `backend/.env` con la IP actual del dispositivo.
2. Desde backend: `python -m uvicorn app.main:app --reload`.
3. Desde frontend: `npm install` y `npm run dev`.
4. En adquisición, pulsa `Vista en vivo`, posiciona la cámara y captura ANTES. La vista previa se detiene al capturar. Repite para DESPUÉS.
5. En procesamiento, arrastra sobre la imagen ANTES un rectángulo que contenga la superficie de interés. Analiza.

## Limitaciones
- La vista previa consume solicitudes HTTP repetidas a la ESP32-CAM; si es lenta, detén la vista antes de capturar.
- No se implementó aún segmentación HSV calibrada ni control de saturación, registro automático ni alineación entre capturas.
- Otsu por intensidad es exploratorio: no mide específicamente fluorescencia.
- Pruebas backend: 96 aprobadas, una prueba heredada fallida (`/api/device/preview` inexistente en versión base).
- Compilación frontend no verificada por instalación incompleta de dependencias en este entorno.
