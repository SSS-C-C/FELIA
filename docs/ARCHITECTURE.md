# ARCHITECTURE.md

**Proyecto:** PROTOTIPO\
**Sistema:** Sistema de Monitoreo de Fluorescencia Residual (SMFR)\
**Versión:** 0.1 --- Arquitectura base\
**Estado:** Baseline de desarrollo\
**Documento precedente:** `docs/REQUIREMENTS.md`

> **Regla de arquitectura:** la interfaz presenta y coordina; el backend
> controla la lógica de aplicación; el módulo de procesamiento contiene
> la lógica científica; la ESP32-CAM adquiere imágenes. Ninguna capa de
> presentación puede redefinir FR ni introducir interpretaciones
> microbiológicas.

------------------------------------------------------------------------

## 1. Objetivo

Definir una arquitectura modular, trazable y viable para implementar el
software del prototipo optoelectrónico de monitoreo de fluorescencia
residual.

La arquitectura debe permitir desarrollar y probar por separado:

-   adquisición de imágenes;
-   procesamiento digital;
-   cálculo de FR;
-   interfaz;
-   persistencia;
-   reportes;
-   integración con ESP32-CAM.

También debe permitir trabajar con imágenes desde archivo mientras el
hardware se encuentra en desarrollo.

------------------------------------------------------------------------

## 2. Arquitectura seleccionada

Se adopta una **aplicación web local con arquitectura
cliente-servidor**.

  Capa                   Tecnología
  ---------------------- ---------------------------
  Frontend               React + TypeScript
  Backend/API            Python + FastAPI
  Procesamiento          OpenCV + NumPy
  Persistencia           SQLite
  Archivos               Sistema de archivos local
  Reportes               ReportLab
  Cámara                 ESP32-CAM / OV2640
  Firmware               C++ / Arduino
  Comunicación inicial   HTTP sobre Wi-Fi
  Pruebas backend        Pytest
  Control de versiones   Git / GitHub

La aplicación podrá ejecutarse inicialmente en una computadora local
conectada a la misma red que la ESP32-CAM.

No se requiere infraestructura cloud para la primera versión.

------------------------------------------------------------------------

## 3. Vista general

``` text
┌──────────────────────────────────────────────┐
│              USUARIO / OPERADOR              │
└──────────────────────┬───────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────┐
│          FRONTEND — React + TypeScript       │
│                                              │
│ Dashboard · Nueva evaluación · Historial     │
│ Detalle · Reportes · Configuración           │
└──────────────────────┬───────────────────────┘
                       │ HTTP / JSON
                       ▼
┌──────────────────────────────────────────────┐
│              BACKEND — FastAPI               │
│                                              │
│ API · Servicios · Validación · Orquestación  │
└───────┬──────────────┬──────────────┬────────┘
        │              │              │
        ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌─────────────┐
│ PROCESSING   │ │ PERSISTENCE  │ │ REPORTING   │
│ OpenCV/NumPy │ │ SQLite/files │ │ ReportLab   │
└──────────────┘ └──────────────┘ └─────────────┘
        ▲
        │ imagen digital
        │
┌───────┴──────────────────────────────────────┐
│ CAMERA SERVICE                              │
│ ESP32CameraSource / FileImageSource         │
└──────────────────────┬───────────────────────┘
                       │ HTTP / Wi-Fi
                       ▼
┌──────────────────────────────────────────────┐
│ ESP32-CAM / OV2640                          │
│ Firmware C++ / Arduino                      │
│ Adquisición y transferencia de imagen       │
└──────────────────────────────────────────────┘
```

------------------------------------------------------------------------

## 4. Principios arquitectónicos

### AR-01 --- Separación de responsabilidades

React no calculará FR.

FastAPI no deberá contener código visual.

El procesamiento científico no deberá depender de React.

La cámara no deberá contener la lógica científica de segmentación y
cuantificación.

### AR-02 --- Procesamiento independiente de la fuente

El módulo científico recibirá una imagen digital independientemente de
si proviene de:

1.  ESP32-CAM; o
2.  archivo local.

Esto permite desarrollar y probar el algoritmo sin depender
continuamente del hardware.

### AR-03 --- Persistencia independiente de la interfaz

Los datos se almacenarán mediante una capa de repositorios/servicios.
Los componentes React no accederán directamente a SQLite.

### AR-04 --- Configuración científica versionada

ROI, representación/canal, preprocesamiento, segmentación y morfología
deberán pertenecer a una configuración identificable.

### AR-05 --- Original inmutable

La imagen original adquirida/importada no deberá sobrescribirse durante
procesamiento.

### AR-06 --- Sin interpretación sanitaria automática

La arquitectura no incluirá un `DisinfectionService`,
`CleanlinessScoreService`, clasificador aprobado/reprobado ni
equivalente.

El resultado científico central será FR.

------------------------------------------------------------------------

## 5. Frontend

### 5.1 Responsabilidad

El frontend será responsable de:

-   interacción con el usuario;
-   formularios;
-   navegación;
-   vista previa;
-   presentación de imágenes;
-   presentación de FR;
-   historial;
-   filtros;
-   visualización de estados técnicos;
-   solicitud de reportes;
-   configuración accesible autorizada.

No implementará el algoritmo científico.

### 5.2 Pantallas base

``` text
Dashboard
Nueva evaluación
  ├── 1. Información
  ├── 2. Adquisición
  ├── 3. Procesamiento
  ├── 4. Resultado
  └── 5. Guardar
Historial
Detalle de evaluación
Reportes
Configuración
```

La pantalla de procesamiento forma parte del flujo de evaluación y no
constituye inicialmente una sección principal independiente.

### 5.3 Sistema visual

El frontend utilizará `tokens.css` como fuente de design tokens.

`DESIGN.md` podrá definir:

-   paleta;
-   tipografía;
-   espaciado;
-   radios;
-   sombras;
-   botones;
-   inputs;
-   tablas;
-   cards;
-   estados técnicos.

No podrá crear nuevas métricas ni modificar el significado científico de
los resultados.

------------------------------------------------------------------------

## 6. Backend

### 6.1 Responsabilidad

FastAPI actuará como capa central de aplicación y deberá:

-   exponer API HTTP;
-   validar solicitudes;
-   crear y recuperar evaluaciones;
-   coordinar captura/importación;
-   invocar procesamiento;
-   gestionar configuraciones;
-   persistir resultados;
-   solicitar generación de reportes;
-   controlar errores de aplicación.

### 6.2 Capas internas

``` text
API / Routers
      │
      ▼
Application Services
      │
      ├────────► Domain
      │
      ├────────► Processing
      │
      ├────────► Camera
      │
      ├────────► Repositories
      │
      └────────► Reporting
```

Los routers deberán ser delgados: reciben solicitudes y delegan la
operación a servicios.

------------------------------------------------------------------------

## 7. Módulo de procesamiento científico

### 7.1 Responsabilidad

`processing/` contendrá exclusivamente operaciones relacionadas con
análisis de imagen y cuantificación.

Pipeline conceptual:

``` text
Imagen original
      ↓
Preprocesamiento
      ↓
Representación/canal configurado
      ↓
ROI
      ↓
Segmentación automática
      ↓
Morfología, si corresponde
      ↓
Máscara binaria
      ↓
Conteo de píxeles
      ↓
FR (%)
      ↓
Artefactos derivados
```

### 7.2 Resultado del procesamiento

El módulo devolverá una estructura equivalente a:

``` text
ProcessingResult
- fluorescent_pixels
- roi_pixels
- fr_percent
- threshold_used
- processing_time_ms
- mask_path / mask data
- overlay_path / overlay data
- processing_configuration_id
```

`threshold_used` se conservará cuando el método implementado genere un
umbral identificable.

### 7.3 Regla de FR

La única fórmula central será:

``` text
FR = fluorescent_pixels / roi_pixels × 100
```

Debe existir una prueba unitaria independiente para esta operación.

### 7.4 Configuración

No se codificarán como verdades científicas inmutables parámetros
todavía pendientes de Fase I.

La configuración deberá poder representar al menos:

``` text
ProcessingConfiguration
- id
- version
- status
- color_space
- channel
- preprocessing
- segmentation_method
- morphology
- roi_definition
- created_at
- notes
```

Estados sugeridos:

``` text
DEVELOPMENT
FROZEN_FOR_VALIDATION
RETIRED
```

Una configuración congelada no se editará en sitio. Un cambio genera una
nueva versión.

------------------------------------------------------------------------

## 8. Subsistema de cámara

Se utilizará el patrón **CameraSource**.

``` text
CameraSource
    │
    ├── ESP32CameraSource
    └── FileImageSource
```

Ambas fuentes entregarán al sistema una imagen digital compatible con el
mismo pipeline.

### ESP32CameraSource

Responsabilidades:

-   consultar disponibilidad;
-   solicitar captura;
-   recibir imagen;
-   detectar fallos básicos de comunicación.

### FileImageSource

Responsabilidades:

-   aceptar archivo compatible;
-   validar lectura;
-   entregar la imagen al mismo flujo.

El procesamiento no deberá saber cuál de las dos fuentes produjo la
imagen.

------------------------------------------------------------------------

## 9. Comunicación ESP32-CAM

### 9.1 Decisión inicial

Se utilizará **HTTP sobre Wi-Fi** como mecanismo inicial de integración.

Razones de ingeniería:

-   arquitectura simple;
-   adecuada para solicitud/respuesta;
-   fácil de probar desde navegador/backend;
-   suficiente para solicitar una captura;
-   evita introducir infraestructura adicional innecesaria.

### 9.2 No adoptado inicialmente

No forman parte del baseline:

-   MQTT;
-   WebSocket obligatorio;
-   streaming continuo obligatorio;
-   cloud;
-   broker;
-   telemetría permanente.

Si posteriormente aparece una necesidad verificable, deberá documentarse
mediante una decisión arquitectónica.

### 9.3 Flujo previsto

``` text
FastAPI
  │
  │ solicitud HTTP
  ▼
ESP32-CAM
  │
  │ captura OV2640
  ▼
imagen digital
  │
  ▼
FastAPI / CameraService
```

La ruta exacta del firmware se definirá cuando se implemente la
integración.

------------------------------------------------------------------------

## 10. Persistencia

### 10.1 SQLite

SQLite almacenará datos estructurados.

No se almacenarán inicialmente imágenes grandes como BLOB salvo que una
necesidad posterior lo justifique.

### 10.2 Sistema de archivos

Se almacenarán en archivos:

-   originales;
-   máscaras;
-   overlays;
-   reportes.

SQLite almacenará sus rutas y relaciones.

### 10.3 Entidades iniciales

``` text
Evaluation
Image
ProcessingConfiguration
ProcessingResult
Report
DeviceConfiguration
```

Entidades administrativas como `Evaluator` o `Establishment` podrán
separarse cuando el modelo de datos determine que aporta normalización
útil.

La definición definitiva corresponde a `DATA_MODEL.md`.

------------------------------------------------------------------------

## 11. Ciclo de vida de una evaluación

Estado inicial propuesto:

``` text
DRAFT
  ↓
IMAGE_ACQUIRED
  ↓
PROCESSED
  ↓
SAVED
  ↓
REPORT_GENERATED
```

Un error no deberá avanzar silenciosamente el estado.

Ejemplo:

``` text
DRAFT
  ↓
fallo de cámara
  ✕
permanece sin IMAGE_ACQUIRED
```

El estado representa progreso técnico, no calidad de limpieza.

------------------------------------------------------------------------

## 12. Flujo completo

### Paso 1 --- Información

Frontend solicita crear evaluación.

``` text
React → POST evaluación → FastAPI → SQLite
```

### Paso 2 --- Adquisición

Usuario elige cámara o archivo.

``` text
React
  ↓
FastAPI
  ↓
CameraSource
  ├─ ESP32-CAM
  └─ archivo
  ↓
Original
```

### Paso 3 --- Procesamiento

``` text
React
  ↓ solicitud
FastAPI
  ↓
ProcessingService
  ↓
OpenCV / NumPy
  ↓
máscara + overlay + FR + tiempo
  ↓
persistencia
```

### Paso 4 --- Resultado

FastAPI devuelve datos y referencias visuales. React únicamente los
representa.

### Paso 5 --- Guardado

Se verifica correspondencia entre evaluación, original, configuración y
resultado.

### Paso 6 --- Reporte

``` text
React → FastAPI → ReportService → ReportLab → PDF
```

El reporte recupera los datos persistidos; no recalcula FR de forma
independiente.

------------------------------------------------------------------------

## 13. Estructura del repositorio

``` text
PROTOTIPO/
│
├── README.md
├── .gitignore
│
├── docs/
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── DATA_MODEL.md
│   ├── API_SPEC.md
│   ├── DESIGN.md
│   ├── TEST_PLAN.md
│   └── TRACEABILITY.md
│
├── firmware/
│   └── esp32_cam/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── domain/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── processing/
│   │   ├── camera/
│   │   ├── reporting/
│   │   └── config/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── features/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── styles/
│   │       └── tokens.css
│   └── package.json
│
├── data/
│   ├── database/
│   ├── images/
│   │   ├── originals/
│   │   ├── masks/
│   │   └── overlays/
│   └── reports/
│
└── scripts/
```

Los directorios vacíos se crearán cuando comience la implementación; no
es necesario llenarlos artificialmente ahora.

------------------------------------------------------------------------

## 14. API preliminar

Estas rutas orientan el diseño. El contrato definitivo se documentará en
`API_SPEC.md`.

``` text
GET    /api/health

GET    /api/device/status
POST   /api/device/test
POST   /api/device/capture

POST   /api/evaluations
GET    /api/evaluations
GET    /api/evaluations/{id}
PUT    /api/evaluations/{id}

POST   /api/evaluations/{id}/image
POST   /api/evaluations/{id}/process

GET    /api/evaluations/{id}/images/original
GET    /api/evaluations/{id}/images/mask
GET    /api/evaluations/{id}/images/overlay

POST   /api/evaluations/{id}/report
GET    /api/evaluations/{id}/report

GET    /api/processing/config
```

No deben implementarse todavía basándose únicamente en esta lista;
`API_SPEC.md` definirá cuerpos, respuestas, errores y estados.

------------------------------------------------------------------------

## 15. Manejo de errores

La aplicación deberá distinguir al menos:

``` text
ValidationError
ImageReadError
CameraConnectionError
CameraCaptureError
ProcessingError
PersistenceError
ReportGenerationError
```

Un error técnico podrá utilizar los colores `warning/error` del sistema
visual.

No deberá convertirse en una interpretación del estado de la superficie.

Ejemplo correcto:

``` text
No fue posible procesar la imagen.
Revise el archivo o realice una nueva captura.
```

Ejemplo incorrecto:

``` text
Superficie no apta.
```

------------------------------------------------------------------------

## 16. Seguridad y límites

El software deberá contribuir a la operación controlada, pero no
declarará que el sistema es clínicamente seguro.

La seguridad UV depende también de:

-   fuente implementada;
-   estructura;
-   accionamiento;
-   geometría;
-   exposición;
-   procedimientos;
-   controles físicos.

La interfaz podrá mostrar estado de iluminación cuando exista
integración real, pero no inferirá "exposición segura".

------------------------------------------------------------------------

## 17. Estrategia de pruebas arquitectónicas

El sistema deberá permitir pruebas independientes.

``` text
Frontend
   → API simulada / backend

Backend
   → tests sin frontend

Processing
   → imágenes y máscaras controladas

CameraService
   → FileImageSource sin ESP32

Persistence
   → base SQLite temporal

Reporting
   → datos de evaluación controlados
```

Esto evita que una falla del hardware impida verificar la fórmula de FR
o la persistencia.

------------------------------------------------------------------------

## 18. Decisiones que quedan abiertas

No se cierran en este documento:

-   marcador definitivo;
-   longitud de onda final;
-   número/disposición de LED;
-   filtrado óptico;
-   geometría final;
-   ROI final;
-   canal HSV u otra representación definitiva;
-   parámetros de preprocesamiento;
-   parámetros morfológicos;
-   referencia experimental definitiva;
-   cantidad de repeticiones;
-   estadística final;
-   umbrales de aceptación.

Son decisiones experimentales/metodológicas, no decisiones que OpenCode
pueda inventar.

------------------------------------------------------------------------

## 19. Decisiones explícitamente rechazadas para v1

### Angular

No se adopta. React + TypeScript satisface las necesidades con menor
complejidad para este proyecto individual.

### Streamlit como aplicación final

No se adopta. Puede conservar valor histórico como prototipo temprano,
pero no será la arquitectura final.

### Node-RED como núcleo

No se adopta porque introduciría una capa adicional sin necesidad
actual.

### MQTT

No se adopta inicialmente. HTTP cubre el patrón actual de solicitud de
captura.

### Cloud obligatorio

No se adopta. La aplicación deberá funcionar localmente.

### Procesamiento en frontend

No se adopta. La lógica científica se mantiene en Python.

### Procesamiento principal en ESP32-CAM

No se adopta. ESP32-CAM se utiliza como subsistema de adquisición y
transferencia; el procesamiento científico se realiza externamente.

------------------------------------------------------------------------

## 20. Reglas para OpenCode

Cuando llegue la fase de implementación, OpenCode deberá:

1.  respetar esta estructura modular;
2.  no mover el cálculo de FR al frontend;
3.  no inventar endpoints sin actualizar `API_SPEC.md`;
4.  no acceder a SQLite directamente desde routers;
5.  no acoplar OpenCV a componentes React;
6.  no hacer que ProcessingService dependa exclusivamente de ESP32-CAM;
7.  conservar originales separados de derivados;
8.  versionar configuración científica;
9.  no introducir interpretaciones microbiológicas;
10. no implementar funcionalidades de Stitch no aprobadas;
11. no modificar parámetros científicos pendientes por conveniencia de
    código;
12. acompañar cambios arquitectónicos importantes con actualización
    documental.

------------------------------------------------------------------------

## 21. Trazabilidad arquitectónica inicial

  Requisito               Componente principal
  ----------------------- ----------------------------------------
  SW-RF-03                CameraService / ESP32CameraSource
  SW-RF-04                FileImageSource
  SW-RF-05                StorageService
  SW-RF-06 a SW-RF-11     ProcessingService
  SW-RF-12 y SW-RF-13     Frontend + API
  SW-RF-14 y SW-RF-15     EvaluationService + Repository
  SW-RF-17                ReportService
  SW-RF-18 y SW-RF-19     ProcessingConfiguration
  SW-RF-20                ProcessingService
  SW-RF-21 y SW-RF-22     Domain + Persistence
  SW-RF-23                CameraService
  SW-RNF-08               Separación frontend/backend/processing
  SW-RNF-09               Processing + tests
  SW-VAL-01               Processing tests
  SW-VAL-02 a SW-VAL-05   Módulo de análisis/validación

------------------------------------------------------------------------

## 22. Criterio de cierre de arquitectura

Esta arquitectura se considerará suficientemente definida para iniciar
implementación cuando existan además:

1.  `DATA_MODEL.md`;
2.  `API_SPEC.md`;
3.  `TEST_PLAN.md`;
4.  `TRACEABILITY.md`;
5.  revisión final de `DESIGN.md` y `tokens.css`.

Hasta entonces puede prepararse la estructura del repositorio, pero no
conviene pedir a OpenCode que genere toda la aplicación de una sola vez.

------------------------------------------------------------------------

**Siguiente documento:** `DATA_MODEL.md`
