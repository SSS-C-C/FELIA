# Prueba ESP32-CAM para SMFR

Este firmware sirve únicamente para verificar **comunicación Wi-Fi y captura JPEG**. No controla UV ni ejecuta FR.

## Antes de cargar

1. Confirma que tu módulo sea **ESP32-CAM AI-Thinker con OV2640**. El sketch trae el mapa de pines de esa variante común. Si tu placa es otra, no la cargues hasta adaptar los pines.
2. Abre `smfr_camera_http/smfr_camera_http.ino` y cambia solamente `WIFI_SSID` y `WIFI_PASSWORD`.
3. En Arduino IDE selecciona la placa compatible con tu ESP32-CAM y carga usando tu ESP32-CAM-MB/programador.
4. Abre el Monitor Serie a 115200 baud. El ESP32 imprimirá su IP.
5. Desde una PC/teléfono en la misma red prueba `http://IP/status` y `http://IP/capture`.

## Conectar con el backend

Copia `backend/.env.example` a `backend/.env` y coloca en `SMFR_ESP32_HOST` la dirección mostrada por el Monitor Serie, incluyendo `http://`.

Después inicia FastAPI y React. En **Nueva evaluación → Prueba de adquisición ESP32-CAM** podrás probar conexión y solicitar una captura diagnóstica.

Los valores iniciales de resolución/calidad JPEG del sketch son solo técnicos para comprobar adquisición. No se consideran configuración experimental definitiva de la tesis.
