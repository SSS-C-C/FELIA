# API_SPEC.md

**Proyecto:** PROTOTIPO --- SMFR\
**Versión:** 0.1\
**Base:** `REQUIREMENTS.md`, `ARCHITECTURE.md`, `DATA_MODEL.md`

## 1. Propósito

Definir el contrato HTTP entre React y FastAPI y el límite de
integración con ESP32-CAM. La API transporta datos y coordina
operaciones; no cambia la definición científica de FR.

Base local propuesta:

``` text
http://localhost:8000/api
```

Formato principal: JSON. Las imágenes podrán recibirse como
`multipart/form-data` o devolverse mediante endpoints de archivo.

## 2. Convenciones

-   IDs internos: UUID/string.
-   Fechas: ISO 8601.
-   Porcentajes FR: número entre 0 y 100.
-   Errores: respuesta estructurada.
-   El frontend nunca envía un `fr_percent` para que sea aceptado como
    resultado científico.
-   El backend calcula FR.
-   No existen campos `disinfection_percent`, `is_clean`, `passed`,
    `microbial_load` ni equivalentes.

Respuesta de error base:

``` json
{
  "error": {
    "code": "IMAGE_READ_ERROR",
    "message": "No fue posible leer la imagen.",
    "details": null
  }
}
```

## 3. Salud del backend

### `GET /api/health`

**200**

``` json
{
  "status": "ok",
  "service": "smfr-backend",
  "version": "0.1.0"
}
```

## 4. Dispositivo

### `GET /api/device/status`

Devuelve disponibilidad técnica conocida del subsistema configurado.

**200**

``` json
{
  "configured": true,
  "available": true,
  "device_type": "ESP32-CAM",
  "host": "192.168.x.x"
}
```

`available=true` solo significa comunicación técnica satisfactoria; no
implica seguridad UV ni validez experimental.

### `POST /api/device/test`

Prueba comunicación sin crear una evaluación.

### `POST /api/device/capture`

Solicita una captura para una evaluación existente.

**Request**

``` json
{
  "evaluation_id": "uuid"
}
```

**201**

``` json
{
  "image_id": "uuid",
  "evaluation_id": "uuid",
  "kind": "ORIGINAL",
  "source": "ESP32_CAM",
  "width_px": 1600,
  "height_px": 1200,
  "created_at": "2026-09-16T15:00:00Z"
}
```

La resolución del ejemplo no constituye una obligación de captura final.

## 5. Evaluaciones

### `POST /api/evaluations`

**Request**

``` json
{
  "phase": "DEVELOPMENT",
  "evaluator_name": "Nombre opcional",
  "evaluator_role": "Rol opcional",
  "institution": "Institución opcional",
  "establishment": "Establecimiento opcional",
  "service": null,
  "sector": null,
  "area": null,
  "surface_type": "Superficie de prueba",
  "evaluation_point": null,
  "marker_name": null,
  "notes": null
}
```

**201**

``` json
{
  "id": "uuid",
  "evaluation_code": "EV-2026-0001",
  "phase": "DEVELOPMENT",
  "status": "DRAFT",
  "created_at": "2026-09-16T15:00:00Z"
}
```

### `GET /api/evaluations`

Filtros iniciales opcionales:

``` text
search
phase
date_from
date_to
establishment
service
surface_type
page
page_size
```

**200**

``` json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 0
}
```

### `GET /api/evaluations/{id}`

Devuelve detalle, imágenes relacionadas, resultado y configuración
identificada.

### `PUT /api/evaluations/{id}`

Permite editar metadatos autorizados.

**Regla:** después de una evaluación de validación procesada, no se
editarán silenciosamente datos que alteren su trazabilidad científica.

## 6. Carga de imagen

### `POST /api/evaluations/{id}/image`

`multipart/form-data`

``` text
file=<imagen>
```

**201**

``` json
{
  "image_id": "uuid",
  "evaluation_id": "uuid",
  "kind": "ORIGINAL",
  "source": "FILE_UPLOAD",
  "file_name": "imagen.jpg"
}
```

Formatos y tamaño máximo se fijarán en implementación/configuración; no
se inventa aquí un límite experimental.

## 7. Procesamiento

### `POST /api/evaluations/{id}/process`

**Request**

``` json
{
  "processing_configuration_id": "uuid"
}
```

No se enviarán desde React parámetros científicos arbitrarios para una
evaluación de validación congelada.

**200**

``` json
{
  "result_id": "uuid",
  "evaluation_id": "uuid",
  "processing_configuration_id": "uuid",
  "fluorescent_pixels": 24800,
  "roi_pixels": 100000,
  "fr_percent": 24.8,
  "threshold_used": 87.0,
  "processing_time_ms": 142.5,
  "images": {
    "original": "/api/evaluations/uuid/images/original",
    "mask": "/api/evaluations/uuid/images/mask",
    "overlay": "/api/evaluations/uuid/images/overlay"
  },
  "scope_note": "Indicador óptico indirecto del proceso de limpieza. El resultado no constituye una medición microbiológica de desinfección."
}
```

Los números son exclusivamente ejemplos de contrato API, no resultados
experimentales.

## 8. Imágenes

``` text
GET /api/evaluations/{id}/images/original
GET /api/evaluations/{id}/images/mask
GET /api/evaluations/{id}/images/overlay
```

Si el artefacto no existe: `404`.

## 9. Configuración de procesamiento

### `GET /api/processing/config`

Lista configuraciones disponibles.

### `GET /api/processing/config/{id}`

Obtiene configuración específica.

### `POST /api/processing/config`

Crea configuración de desarrollo.

### `POST /api/processing/config/{id}/freeze`

Congela una configuración para validación.

Una configuración `FROZEN_FOR_VALIDATION` no se modifica en sitio.

No se define endpoint genérico de edición de una configuración
congelada.

## 10. Referencia de validación

### `POST /api/evaluations/{id}/validation-reference`

Disponible cuando la evaluación corresponde a validación técnica.

**Request conceptual**

``` json
{
  "reference_type": "PENDING_FINAL_PROTOCOL",
  "fr_reference_percent": null,
  "domain_description": "Dominio correspondiente a la ROI",
  "procedure_description": "Procedimiento independiente documentado"
}
```

La estructura existe para trazabilidad; el procedimiento experimental
definitivo se cerrará antes de Fase II.

### `GET /api/evaluations/{id}/validation-reference`

Devuelve la referencia asociada.

El error absoluto podrá ser calculado por backend cuando exista
`fr_reference_percent`:

``` text
|FR - FR_ref|
```

## 11. Reportes

### `POST /api/evaluations/{id}/report`

Genera un PDF desde datos persistidos.

**201**

``` json
{
  "report_id": "uuid",
  "evaluation_id": "uuid",
  "generated_at": "2026-09-16T15:10:00Z"
}
```

### `GET /api/evaluations/{id}/report`

Devuelve el reporte vigente o la referencia al archivo correspondiente.

Título: **Reporte de evaluación de fluorescencia residual en
superficie**.

## 12. Estados HTTP

  Estado   Uso
  -------- --------------------------------------------
  200      operación correcta
  201      recurso creado
  400      solicitud inválida
  404      recurso no encontrado
  409      conflicto de estado/configuración
  422      validación de datos
  500      error interno controlado
  503      dispositivo/servicio técnico no disponible

## 13. Códigos de error

``` text
VALIDATION_ERROR
EVALUATION_NOT_FOUND
IMAGE_NOT_FOUND
IMAGE_READ_ERROR
CAMERA_NOT_CONFIGURED
CAMERA_CONNECTION_ERROR
CAMERA_CAPTURE_ERROR
PROCESSING_CONFIG_NOT_FOUND
PROCESSING_CONFIG_FROZEN
PROCESSING_ERROR
PERSISTENCE_ERROR
REPORT_GENERATION_ERROR
INVALID_EVALUATION_STATE
```

## 14. Reglas de seguridad semántica

La API no devolverá conclusiones automáticas sobre:

-   limpieza aprobada;
-   contaminación;
-   microorganismos;
-   eficacia microbiológica;
-   porcentaje de desinfección.

Los estados `ok`, `available`, `success` o equivalentes describen
exclusivamente operaciones técnicas.

## 15. Flujo API principal

``` text
POST /evaluations
        ↓
POST /evaluations/{id}/image
        o
POST /device/capture
        ↓
POST /evaluations/{id}/process
        ↓
GET /evaluations/{id}
        ↓
POST /evaluations/{id}/report
```

## 16. Regla para OpenCode

OpenCode implementará primero estos contratos. Si necesita cambiar una
ruta, cuerpo o responsabilidad, deberá actualizar este documento y
comprobar `REQUIREMENTS.md` y `DATA_MODEL.md`. No añadirá endpoints de
telemetría, autenticación compleja, cloud, MQTT o clasificación
sanitaria sin requisito aprobado.
