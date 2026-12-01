# TRACEABILITY.md

**Proyecto:** PROTOTIPO --- SMFR\
**Versión:** 0.1\
**Propósito:** vincular tesis → requisito software → componente →
dato/API → prueba.

## 1. Regla

La trazabilidad demuestra correspondencia de ingeniería. No demuestra
por sí misma cumplimiento experimental.

## 2. Matriz principal

  ----------------------------------------------------------------------------------------------------
  Fuente tesis   Requisito      Componente                Dato/API principal            Prueba
                 software                                                               
  -------------- -------------- ------------------------- ----------------------------- --------------
  RF-02 / RT-02  SW-RF-03       CameraService /           `/device/capture`, ImageAsset T-016, T-017
  / RT-04                       ESP32CameraSource                                       

  RF-02          SW-RF-04       FileImageSource           `/evaluations/{id}/image`     T-005, T-006

  RF-06 / RT-07  SW-RF-05       StorageService            ImageAsset ORIGINAL           T-007

  RF-03 / RT-05  SW-RF-06       ProcessingService         roi config                    T-001, T-002

  RF-03 / RT-05  SW-RF-07/08    ProcessingConfiguration   preprocessing/color/channel   T-004, T-011

  RF-03 / RT-05  SW-RF-09       ProcessingService         mask/threshold                T-008

  RF-03 / RT-05  SW-RF-10       ProcessingService         morphology config             T-011, T-012

  RF-04 / RT-05  SW-RF-11       ProcessingService         fluorescent_pixels,           T-001, T-003
                                                          roi_pixels, fr_percent        

  RF-05 / RT-08  SW-RF-12       React + Evaluation API    original/mask/overlay/FR      T-008, T-018

  Alcance        SW-RF-13       React + ReportService     scope_note                    T-020
  metodológico                                                                          

  RF-06 / RT-07  SW-RF-14       Repository                SQLite/files                  T-009

  RF-06          SW-RF-15/16    EvaluationService + React GET `/evaluations`            T-009, T-015

  RT-08          SW-RF-17       ReportService             `/report`                     T-014

  RT-05 /        SW-RF-18/19    ProcessingConfiguration   config endpoints              T-011, T-012
  metodología                                                                           

  RNF-03         SW-RF-20       ProcessingService         processing_time_ms            T-013

  Metodología    SW-RF-21       Evaluation                phase                         T-009
  fases I-II-III                                                                        

  RT-07          SW-RF-22       Repositories/FKs          relaciones DB                 T-008, T-009

  Integración    SW-RF-23       CameraService             `/device/status`              T-016

  Flujo integral SW-RF-24       EvaluationService         POST `/evaluations`           T-010, T-018

  RNF-01 / PV-01 SW-VAL-02/03   Validation analysis       ValidationReference           VAL-EXP-01
  / RT-06                                                                               

  RNF-02 / PV-03 SW-VAL-04      Datos experimentales      evaluaciones repetidas        VAL-EXP-02
  / RT-04                                                                               

  PV-04          SW-VAL-05      análisis complementario   máscara referencia            VAL-EXP-03

  RNF-03         SW-RNF-03      ProcessingService         processing_time_ms            VAL-EXP-04
  ----------------------------------------------------------------------------------------------------

## 3. Trazabilidad del resultado FR

``` text
Tesis RF-04 / RT-05
        ↓
SW-RF-11
        ↓
ProcessingService
        ↓
fluorescent_pixels + roi_pixels
        ↓
FR = fluorescent_pixels / roi_pixels × 100
        ↓
ProcessingResult.fr_percent
        ↓
API
        ↓
React / Reporte
        ↓
T-001
```

React y ReportLab presentan el valor persistido; no implementan una
fórmula alternativa.

## 4. Trazabilidad de validación

``` text
RNF-01 + PV-01 + RT-06
        ↓
referencia independiente
        ↓
FR_ref
        ↓
|FR - FR_ref|
        ↓
VAL-EXP-01
```

``` text
RNF-02 + PV-03 + RT-04
        ↓
adquisiciones repetidas estandarizadas
        ↓
múltiples FR
        ↓
análisis de dispersión justificado
        ↓
VAL-EXP-02
```

## 5. Trazabilidad de configuración

``` text
Fase I
   ↓
DEV-*
   ↓
ajustes documentados
   ↓
cierre de configuración
   ↓
FROZEN_FOR_VALIDATION
   ↓
VALIDATION-*
   ↓
Fase II
```

Si cambia un parámetro científico que afecta FR, se crea una nueva
versión y se conserva la anterior.

## 6. Trazabilidad visual

`DESIGN.md` y `tokens.css` trazan presentación, no ciencia.

``` text
tokens.css
   → colores/tipografía/componentes

REQUIREMENTS.md
   → significado de FR y prohibiciones

React
   → combina ambos sin modificar significado científico
```

Los colores success/warning/error se limitan a estados técnicos.

## 7. Exclusiones trazables

  Elemento                               Estado
  -------------------------------------- ---------------------------------
  porcentaje de desinfección             prohibido como derivación de FR
  carga microbiana desde FR              fuera de alcance
  detección de microorganismos           fuera de alcance
  umbral satisfactorio/insatisfactorio   no definido
  WebSocket obligatorio                  no requerido
  MQTT                                   no requerido v1
  FPS/RSSI/batería                       no requeridos
  cloud                                  no requerido v1
  Streamlit final                        reemplazado por React/FastAPI
  procesamiento científico en React      rechazado

## 8. Control de cambios

Cuando se modifique un requisito importante se revisarán, en este orden:

``` text
REQUIREMENTS.md
      ↓
ARCHITECTURE.md / DATA_MODEL.md
      ↓
API_SPEC.md
      ↓
TEST_PLAN.md
      ↓
TRACEABILITY.md
      ↓
implementación
```

No todo cambio visual requiere modificar la metodología. No todo cambio
metodológico puede resolverse únicamente cambiando la interfaz.

## 9. Cierre documental previo a implementación

Con los siguientes archivos presentes y coherentes:

``` text
REQUIREMENTS.md
ARCHITECTURE.md
DATA_MODEL.md
API_SPEC.md
TEST_PLAN.md
TRACEABILITY.md
DESIGN.md
tokens.css
```

el proyecto dispone de documentación suficiente para iniciar
implementación incremental con OpenCode.

La documentación no congela los parámetros experimentales que la tesis
deja explícitamente pendientes de Fase I.
