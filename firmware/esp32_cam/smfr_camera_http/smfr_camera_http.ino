/*
  SMFR - firmware diagnóstico de adquisición HTTP
  ESP32-CAM AI-Thinker + OV2640

  Objetivo:
  - Comprobar adquisición de imágenes actuales mediante HTTP.
  - No controla iluminación UV.
*/

#include "esp_camera.h"
#include <WiFi.h>
#include <WebServer.h>

// ============================================================
// WIFI
// Coloca aquí tus credenciales.
// ============================================================

const char* WIFI_SSID = "PON_AQUI_TU_WIFI";
const char* WIFI_PASSWORD = "PON_AQUI_TU_CLAVE";


// ============================================================
// PINOUT ESP32-CAM AI-THINKER + OV2640
// ============================================================

#define PWDN_GPIO_NUM 32
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM 0
#define SIOD_GPIO_NUM 26
#define SIOC_GPIO_NUM 27

#define Y9_GPIO_NUM 35
#define Y8_GPIO_NUM 34
#define Y7_GPIO_NUM 39
#define Y6_GPIO_NUM 36
#define Y5_GPIO_NUM 21
#define Y4_GPIO_NUM 19
#define Y3_GPIO_NUM 18
#define Y2_GPIO_NUM 5

#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM 23
#define PCLK_GPIO_NUM 22


WebServer server(80);


// ============================================================
// ESTADO
// ============================================================

void handleStatus() {

  String body =
    String("{\"status\":\"ok\",")
    + "\"device\":\"ESP32-CAM\","
    + "\"ip\":\""
    + WiFi.localIP().toString()
    + "\"}";

  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", body);
}


void handleSettings() {
  sensor_t* s = esp_camera_sensor_get();
  if (!s) {
    server.send(500, "application/json", "{\"error\":\"sensor unavailable\"}");
    return;
  }

  bool lock = server.hasArg("lock") ? (server.arg("lock").toInt() != 0) : true;
  int aecValue = server.hasArg("aec_value") ? constrain(server.arg("aec_value").toInt(), 0, 1200) : 300;
  int agcGain = server.hasArg("agc_gain") ? constrain(server.arg("agc_gain").toInt(), 0, 30) : 4;

  if (lock) {
    s->set_exposure_ctrl(s, 0);
    s->set_aec2(s, 0);
    s->set_gain_ctrl(s, 0);
    s->set_aec_value(s, aecValue);
    s->set_agc_gain(s, agcGain);
  } else {
    s->set_exposure_ctrl(s, 1);
    s->set_gain_ctrl(s, 1);
  }

  String body =
    String("{\"ok\":true,")
    + "\"lock_exposure\":" + (lock ? "true" : "false") + ","
    + "\"aec_value\":" + String(aecValue) + ","
    + "\"agc_gain\":" + String(agcGain)
    + "}";

  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "application/json", body);
}


// ============================================================
// CAPTURA
// ============================================================

void handleCapture() {

  Serial.println("Solicitud de captura recibida");

  /*
    Con CAMERA_GRAB_LATEST + 2 buffers, el driver prioriza
    los frames recientes en vez de mantener una cola FIFO
    de imágenes antiguas.
  */

  camera_fb_t* fb = esp_camera_fb_get();

  if (!fb) {
    Serial.println("ERROR: no se pudo obtener frame");
    server.send(
      500,
      "text/plain",
      "camera capture failed");
    return;
  }

  Serial.printf(
    "Frame: %u bytes, %ux%u\n",
    fb->len,
    fb->width,
    fb->height);

  // Evitar caché HTTP/navegador
  server.sendHeader(
    "Cache-Control",
    "no-store, no-cache, must-revalidate, max-age=0");

  server.sendHeader(
    "Pragma",
    "no-cache");

  server.sendHeader(
    "Expires",
    "0");

  server.setContentLength(fb->len);

  server.send(
    200,
    "image/jpeg",
    "");

  WiFiClient client = server.client();

  client.write(
    fb->buf,
    fb->len);

  esp_camera_fb_return(fb);

  Serial.println("Captura enviada");
}


// ============================================================
// SETUP
// ============================================================

void setup() {

  Serial.begin(115200);
  delay(1000);

  Serial.println();
  Serial.println("==============================");
  Serial.println("SMFR - ESP32-CAM");
  Serial.println("==============================");


  // ----------------------------------------------------------
  // CONFIGURACIÓN DE CÁMARA
  // ----------------------------------------------------------

  camera_config_t config = {};

  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;

  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;

  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;

  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;

  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;

  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;

  config.xclk_freq_hz = 20000000;

  config.pixel_format = PIXFORMAT_JPEG;


  // ----------------------------------------------------------
  // BUFFER DE CAPTURA
  // ----------------------------------------------------------

if (psramFound()) {
  config.frame_size = FRAMESIZE_SVGA;
  config.jpeg_quality = 12;
  config.fb_count = 2;
  config.grab_mode = CAMERA_GRAB_LATEST;
} else {
  config.frame_size = FRAMESIZE_VGA;
  config.jpeg_quality = 14;
  config.fb_count = 1;
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
}

  // ----------------------------------------------------------
  // INICIALIZAR CÁMARA
  // ----------------------------------------------------------

  esp_err_t err = esp_camera_init(&config);

  if (err != ESP_OK) {

    Serial.printf(
      "ERROR al iniciar cámara: 0x%x\n",
      err);

    return;
  }

  Serial.println("Camara inicializada");


  // ----------------------------------------------------------
  // WIFI
  // ----------------------------------------------------------

  WiFi.mode(WIFI_STA);

  WiFi.begin(
    WIFI_SSID,
    WIFI_PASSWORD);

  Serial.print("Conectando WiFi");

  while (WiFi.status() != WL_CONNECTED) {

    delay(500);

    Serial.print(".");
  }

  Serial.println();

  Serial.print("IP ESP32-CAM: ");
  Serial.println(WiFi.localIP());


  // ----------------------------------------------------------
  // SERVIDOR HTTP
  // ----------------------------------------------------------

  server.on(
    "/status",
    HTTP_GET,
    handleStatus);

  server.on(
    "/capture",
    HTTP_GET,
    handleCapture);

  server.on(
    "/settings",
    HTTP_GET,
    handleSettings);

  server.begin();

  Serial.println("Servidor HTTP iniciado");

  Serial.print("Status: http://");
  Serial.print(WiFi.localIP());
  Serial.println("/status");

  Serial.print("Capture: http://");
  Serial.print(WiFi.localIP());
  Serial.println("/capture");
}


// ============================================================
// LOOP
// ============================================================

void loop() {

  server.handleClient();

  delay(2);
}