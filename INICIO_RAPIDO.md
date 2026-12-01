# Inicio rápido FELIA

## Interfaz y API

Sigue los pasos de instalación e inicio en [README.md](./README.md). La
interfaz corre en `http://127.0.0.1:5174` y la API en
`http://127.0.0.1:8011`.

## Probar la ESP32-CAM

1. El firmware
   `firmware/esp32_cam/smfr_camera_http/smfr_camera_http.ino` está preparado
   para ESP32-CAM AI-Thinker + OV2640. Confirma el modelo de tu placa.
2. Reemplaza `PON_AQUI_TU_WIFI` y `PON_AQUI_TU_CLAVE` por las credenciales
   Wi-Fi locales antes de cargar el sketch. No publiques esas credenciales.
   El computador y la ESP32-CAM deben estar en la misma red.
3. Carga el sketch y abre el Monitor Serie a 115200 baudios. Copia la IP que
   informa la placa.
4. Copia `backend/.env.example` a `backend/.env` y configura
   `SMFR_ESP32_HOST=http://IP_REAL`.
5. Reinicia FastAPI. En FELIA, abre Nueva evaluación, prueba la conexión y
   captura una imagen.

La captura es diagnóstica; no constituye por sí sola validación experimental
ni resultado de fluorescencia residual.
