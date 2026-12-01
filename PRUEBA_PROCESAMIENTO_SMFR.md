# SMFR — Integración preliminar de procesamiento

Esta entrega integra el pipeline existente (OpenCV/Otsu) en `POST /api/processing/preview` y en el flujo **Nueva evaluación** de React.

## Uso
1. En `backend`, configurar `.env` local según `.env.example` (el `.env` real no se distribuye), instalar `requirements.txt` y ejecutar `uvicorn app.main:app --reload`.
2. En `frontend`, ejecutar `npm install` y `npm run dev`.
3. En **Nueva evaluación**, completar los campos, capturar con ESP32-CAM, continuar a **Procesamiento**, elegir explícitamente GRAY o RGB/canal, elegir ROI (imagen completa o círculo), y pulsar **Procesar imagen**.
4. Examinar FR (%), máscara y superposición. Ajustar configuraciones y repetir con imágenes reales del gel naranja y verde.

## Limitaciones
- Otsu es candidato sin validación; el área clasificada no demuestra eliminación microbiológica.
- La ROI circular se introduce en coordenadas de píxel (no se infiere geometría ni calibra escala).
- La vista previa no guarda imágenes, resultados ni registros en SQLite; no genera reportes.
- No se cambió el firmware ESP32-CAM. Control UV y bloqueo de exposición automática aún pendientes.
- Las imágenes JPEG se transmiten en base64 al backend; esta ruta es solo para prototipado.

## Verificación
`cd backend && pytest -q tests/test_processing_preview_api.py tests/test_processing` — 53 pruebas superadas en el entorno de preparación.
Una prueba preexistente en `tests/test_device_api.py` espera `/api/device/preview`, que no existe en la implementación de adquisición actual (404 frente a 409); no fue corregida porque queda fuera de esta integración.
