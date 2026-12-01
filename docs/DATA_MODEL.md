# DATA_MODEL.md

**Proyecto:** PROTOTIPO\
**Sistema:** Sistema de Monitoreo de Fluorescencia Residual (SMFR)\
**Versión:** 0.1 --- Modelo de datos base\
**Estado:** Baseline previo a implementación\
**Documentos precedentes:** `docs/REQUIREMENTS.md`,
`docs/ARCHITECTURE.md`

> **Regla principal:** la base de datos conserva trazabilidad del
> resultado óptico. No almacenará ni derivará automáticamente
> diagnósticos microbiológicos, porcentajes de desinfección, categorías
> limpio/sucio ni umbrales sanitarios.

------------------------------------------------------------------------

## 1. Objetivo

Definir qué información debe persistir el software, cómo se relacionan
los registros y qué datos pertenecen a cada evaluación.

El modelo debe soportar:

-   desarrollo/configuración;
-   validación técnica;
-   demostración funcional;
-   adquisición desde ESP32-CAM;
-   carga de imágenes desde archivo;
-   procesamiento versionado;
-   cálculo de FR;
-   conservación de originales y derivados;
-   historial;
-   reportes;
-   comparación futura con una referencia independiente.

SQLite almacenará datos estructurados. Las imágenes y reportes se
conservarán inicialmente en el sistema de archivos y SQLite almacenará
sus rutas.

------------------------------------------------------------------------

## 2. Principios del modelo

### DM-01 --- Evaluación como entidad central

`Evaluation` será el registro principal que vincula contexto,
adquisición, imágenes, resultado, configuración y reporte.

### DM-02 --- Original separado de derivados

La imagen original no se sobrescribirá. Máscara y overlay serán
artefactos derivados independientes.

### DM-03 --- Resultado separado de interpretación

`ProcessingResult` almacenará magnitudes ópticas y computacionales. No
contendrá campos como:

``` text
disinfection_percent
cleanliness_score
microbial_load
is_clean
is_disinfected
passed
failed
```

### DM-04 --- Configuración versionada

Cada resultado deberá identificar la configuración exacta que lo
produjo.

### DM-05 --- Registros experimentales diferenciados

Los datos de desarrollo, validación y demostración funcional deberán
poder distinguirse.

### DM-06 --- Referencia independiente

La referencia utilizada en validación no se mezclará con el resultado
calculado por el prototipo.

### DM-07 --- Datos desconocidos son NULL

Un dato no medido, no definido o no aplicable deberá representarse como
`NULL`, no como cero, cadena vacía o valor inventado.

### DM-08 --- Unidades explícitas

Cuando una magnitud requiera unidad, el modelo deberá conservarla o
definirla inequívocamente en el esquema.

------------------------------------------------------------------------

## 3. Diagrama lógico

``` text
Evaluation
   │
   ├───────────────< ImageAsset
   │
   ├───────────────0..1 ProcessingResult
   │                         │
   │                         └────── ProcessingConfiguration
   │
   ├───────────────0..* Report
   │
   └───────────────0..1 ValidationReference

DeviceConfiguration
   │
   └──── información de integración ESP32-CAM

ProcessingConfiguration
   │
   └───────────────< ProcessingResult
```

Para la primera versión se favorece un modelo pequeño y explícito.
Entidades como `Evaluator`, `Establishment` o catálogos separados podrán
normalizarse posteriormente si existe una necesidad real.

------------------------------------------------------------------------

# 4. Entidad `Evaluation`

Representa una evaluación o registro experimental.

## 4.1 Campos

  Campo                  Tipo lógico     Obligatorio Descripción
  ---------------------- ------------- ------------- ------------------------------
  `id`                   UUID/string              Sí Identificador único
  `created_at`           datetime                 Sí Fecha/hora de creación
  `updated_at`           datetime                 Sí Última modificación
  `evaluation_code`      string                   Sí Código legible de evaluación
  `phase`                enum                     Sí Fase experimental
  `status`               enum                     Sí Estado técnico del flujo
  `acquisition_source`   enum                     No Cámara o archivo
  `evaluator_name`       string                   No Evaluador, si se registra
  `evaluator_role`       string                   No Rol/cargo
  `institution`          string                   No Institución
  `establishment`        string                   No Establecimiento
  `service`              string                   No Servicio
  `sector`               string                   No Sector
  `area`                 string                   No Área
  `surface_type`         string                   No Tipo/material de superficie
  `evaluation_point`     string                   No Punto o ubicación específica
  `marker_name`          string                   No Marcador utilizado
  `notes`                text                     No Observaciones
  `incidents`            text                     No Incidencias documentadas

## 4.2 `phase`

Valores iniciales:

``` text
DEVELOPMENT
TECHNICAL_VALIDATION
FUNCTIONAL_DEMONSTRATION
```

No representan calidad de la superficie.

## 4.3 `status`

``` text
DRAFT
IMAGE_ACQUIRED
PROCESSED
SAVED
REPORT_GENERATED
```

El estado describe progreso técnico.

No se crearán estados:

``` text
CLEAN
DIRTY
DISINFECTED
CONTAMINATED
APPROVED
REJECTED
```

## 4.4 `acquisition_source`

``` text
ESP32_CAM
FILE_UPLOAD
```

El origen no deberá modificar la fórmula de procesamiento.

------------------------------------------------------------------------

# 5. Entidad `ImageAsset`

Representa una imagen relacionada con una evaluación.

## 5.1 Campos

  Campo               Tipo lógico     Obligatorio Descripción
  ------------------- ------------- ------------- -------------------------
  `id`                UUID/string              Sí Identificador
  `evaluation_id`     FK                       Sí Evaluación propietaria
  `kind`              enum                     Sí Tipo de artefacto
  `file_path`         string                   Sí Ruta local
  `file_name`         string                   Sí Nombre del archivo
  `mime_type`         string                   No Tipo MIME
  `width_px`          integer                  No Ancho
  `height_px`         integer                  No Alto
  `created_at`        datetime                 Sí Fecha/hora
  `source_image_id`   FK nullable              No Original del que deriva
  `notes`             text                     No Observaciones técnicas

## 5.2 Tipos

``` text
ORIGINAL
MASK
OVERLAY
ROI_PREVIEW
```

`ORIGINAL` no deberá ser modificado por operaciones posteriores.

`MASK`, `OVERLAY` y `ROI_PREVIEW` son derivados.

## 5.3 Regla de rutas

Se propone:

``` text
data/images/originals/
data/images/masks/
data/images/overlays/
```

La ruta almacenada deberá ser preferentemente relativa al
proyecto/directorio de datos, evitando rutas absolutas dependientes de
una computadora concreta.

------------------------------------------------------------------------

# 6. Entidad `ProcessingConfiguration`

Representa una configuración científica reproducible del pipeline.

## 6.1 Campos

  --------------------------------------------------------------------------------------------
  Campo                   Tipo lógico                Obligatorio Descripción
  ----------------------- ---------------- --------------------- -----------------------------
  `id`                    UUID/string                         Sí Identificador

  `version`               string                              Sí Versión legible y única

  `status`                enum                                Sí Estado de configuración

  `created_at`            datetime                            Sí Creación

  `description`           text                                No Descripción

  `color_space`           string                              No Representación seleccionada

  `channel`               string                              No Canal/componente

  `preprocessing_json`    JSON/text                           No Parámetros de
                                                                 preprocesamiento

  `segmentation_method`   string                              No Método

  `segmentation_json`     JSON/text                           No Parámetros

  `morphology_json`       JSON/text                           No Operaciones/parámetros

  `roi_method`            string                              No Método de definición de ROI

  `roi_config_json`       JSON/text                           No Parámetros de ROI

  `software_version`      string                              No Versión del software

  `notes`                 text                                No Justificación/observaciones
  --------------------------------------------------------------------------------------------

SQLite podrá almacenar las configuraciones JSON como `TEXT`,
serializadas de manera controlada.

## 6.2 Estados

``` text
DEVELOPMENT
FROZEN_FOR_VALIDATION
RETIRED
```

## 6.3 Inmutabilidad de validación

Una configuración `FROZEN_FOR_VALIDATION` no se editará para cambiar
parámetros científicos.

Si cambia cualquier parámetro que pueda afectar FR:

``` text
VALIDATION-1.0
        ↓ cambio
VALIDATION-1.1
```

o una nueva versión equivalente.

Los registros históricos conservarán referencia a la versión anterior.

------------------------------------------------------------------------

# 7. Entidad `ProcessingResult`

Representa la salida cuantitativa de una ejecución válida del pipeline.

## 7.1 Campos

  --------------------------------------------------------------------------------------------------
  Campo                           Tipo lógico                Obligatorio Descripción
  ------------------------------- ---------------- --------------------- ---------------------------
  `id`                            UUID/string                         Sí Identificador

  `evaluation_id`                 FK                                  Sí Evaluación

  `processing_configuration_id`   FK                                  Sí Configuración utilizada

  `original_image_id`             FK                                  Sí Imagen procesada

  `mask_image_id`                 FK                                  Sí Máscara resultante

  `overlay_image_id`              FK nullable                         No Overlay

  `fluorescent_pixels`            integer                             Sí Píxeles clasificados
                                                                         fluorescentes

  `roi_pixels`                    integer                             Sí Píxeles totales válidos de
                                                                         ROI

  `fr_percent`                    decimal/float                       Sí FR (%)

  `threshold_used`                float nullable                      No Umbral obtenido/usado, si
                                                                         aplica

  `processing_time_ms`            float nullable                      No Duración computacional
                                                                         definida

  `processed_at`                  datetime                            Sí Fecha/hora

  `algorithm_notes`               text                                No Incidencias/observaciones
  --------------------------------------------------------------------------------------------------

## 7.2 Restricciones

``` text
fluorescent_pixels >= 0
roi_pixels > 0
fluorescent_pixels <= roi_pixels
0 <= fr_percent <= 100
processing_time_ms >= 0   (si existe)
```

## 7.3 Cálculo

``` text
fr_percent =
    fluorescent_pixels / roi_pixels * 100
```

El backend calculará FR.

La base de datos no utilizará un valor introducido manualmente por el
frontend como fuente primaria del resultado.

## 7.4 Precisión de almacenamiento

El valor podrá almacenarse con precisión suficiente para conservar el
resultado computacional. El número de decimales mostrado en
interfaz/reportes será una decisión de presentación y no deberá
modificar el valor persistido.

------------------------------------------------------------------------

# 8. Entidad `ValidationReference`

Representa la referencia independiente de la misma magnitud utilizada
durante la validación técnica.

Esta entidad **no significa que el procedimiento experimental definitivo
ya esté cerrado**.

## 8.1 Campos

  -------------------------------------------------------------------------------------
  Campo                     Tipo lógico                Obligatorio Descripción
  ------------------------- ---------------- --------------------- --------------------
  `id`                      UUID/string                         Sí Identificador

  `evaluation_id`           FK                                  Sí Evaluación asociada

  `reference_type`          string                              Sí Tipo de referencia

  `fr_reference_percent`    float                               No FR de referencia
                                                                   cuando corresponda

  `reference_mask_path`     string                              No Máscara
                                                                   independiente, si
                                                                   existe

  `domain_description`      text                                Sí Dominio de
                                                                   comparación

  `procedure_description`   text                                Sí Cómo se obtuvo
                                                                   independientemente

  `created_at`              datetime                            Sí Registro

  `notes`                   text                                No Observaciones
  -------------------------------------------------------------------------------------

## 8.2 Regla

`fr_reference_percent` no deberá calcularse a partir del mismo resultado
que pretende validar.

La referencia deberá documentarse mediante procedimiento independiente.

## 8.3 Error

Cuando exista FR de referencia:

``` text
absolute_error_pp = |fr_percent - fr_reference_percent|
```

El error se expresa en puntos porcentuales si ambos valores están en
porcentaje.

### ¿Guardar o calcular `absolute_error_pp`?

Para v1 se recomienda **calcularlo a partir de los datos persistidos**,
evitando duplicación innecesaria.

Si posteriormente se necesita congelar resultados de análisis
estadístico, se diseñará una entidad específica de análisis.

------------------------------------------------------------------------

# 9. Entidad `Report`

Representa un documento generado a partir de una evaluación persistida.

## 9.1 Campos

  Campo              Tipo lógico     Obligatorio Descripción
  ------------------ ------------- ------------- ----------------------
  `id`               UUID/string              Sí Identificador
  `evaluation_id`    FK                       Sí Evaluación
  `file_path`        string                   Sí Ruta del PDF
  `generated_at`     datetime                 Sí Generación
  `report_version`   string                   No Versión de plantilla
  `notes`            text                     No Observaciones

## 9.2 Regla

El reporte no recalculará FR mediante una implementación separada.

Deberá recuperar el resultado persistido y su trazabilidad.

Título previsto:

``` text
Reporte de evaluación de fluorescencia residual en superficie
```

------------------------------------------------------------------------

# 10. Entidad `DeviceConfiguration`

Almacena configuración de integración del dispositivo, no resultados
científicos.

## 10.1 Campos

  Campo                Tipo lógico     Obligatorio Descripción
  -------------------- ------------- ------------- -------------------------
  `id`                 UUID/string              Sí Identificador
  `device_name`        string                   Sí Nombre
  `device_type`        string                   Sí Ej. ESP32-CAM
  `host`               string                   No IP/hostname configurado
  `capture_endpoint`   string                   No Endpoint de captura
  `enabled`            boolean                  Sí Uso habilitado
  `created_at`         datetime                 Sí Creación
  `updated_at`         datetime                 Sí Modificación
  `notes`              text                     No Observaciones

No se incluyen inicialmente:

``` text
battery_percent
fps
rssi_history
websocket_channel
cloud_device_id
```

Podrán añadirse solo si se convierten en requisitos reales.

------------------------------------------------------------------------

# 11. Datos de adquisición

La metodología exige documentar condiciones relevantes, pero varios
parámetros físicos todavía se cerrarán en Fase I.

Para no rigidizar prematuramente el esquema, la evaluación podrá incluir
un bloque estructurado de adquisición.

Entidad opcional recomendada para implementación:

## `AcquisitionMetadata`

  Campo                        Tipo lógico     Obligatorio
  ---------------------------- ------------- -------------
  `id`                         UUID/string              Sí
  `evaluation_id`              FK                       Sí
  `captured_at`                datetime                 No
  `camera_model`               string                   No
  `image_format`               string                   No
  `distance_mm`                float                    No
  `geometry_notes`             text                     No
  `illumination_notes`         text                     No
  `ambient_light_notes`        text                     No
  `camera_settings_json`       JSON/text                No
  `electrical_config_notes`    text                     No
  `marker_application_notes`   text                     No
  `removal_notes`              text                     No

No se obliga a llenar campos que no hayan sido realmente
medidos/documentados.

`distance_mm` solo se utilizará si el protocolo definitivo establece y
registra esa magnitud.

------------------------------------------------------------------------

# 12. Demostración antes/después

La Fase III podrá comparar descriptivamente FR antes y después de la
remoción del marcador.

No se almacenará como "eficacia de desinfección".

Para vincular registros se propone en `Evaluation` un campo opcional:

``` text
comparison_group_id
```

Dos evaluaciones podrán compartirlo:

``` text
Grupo DEMO-001
   ├── evaluación BEFORE
   └── evaluación AFTER
```

y un campo opcional:

``` text
functional_stage:
BEFORE_REMOVAL
AFTER_REMOVAL
NULL
```

La diferencia de FR podrá calcularse posteriormente sin cambiar el
significado de FR.

------------------------------------------------------------------------

# 13. Relaciones y cardinalidad

## Evaluation → ImageAsset

``` text
1 : N
```

Una evaluación puede tener original, máscara, overlay y otras
representaciones.

## Evaluation → ProcessingResult

Baseline:

``` text
1 : 0..1 resultado oficial vigente
```

Durante desarrollo pueden existir múltiples ejecuciones temporales, pero
**no se recomienda almacenar silenciosamente múltiples resultados como
si todos fueran el resultado oficial**.

Si se necesita conservar cada corrida experimental del algoritmo, se
ampliará el modelo a `ProcessingRun`.

## ProcessingConfiguration → ProcessingResult

``` text
1 : N
```

Una configuración puede utilizarse en muchas evaluaciones.

## Evaluation → ValidationReference

``` text
1 : 0..1
```

En v1 una evaluación de validación tendrá como máximo una referencia
principal de la misma magnitud.

## Evaluation → Report

``` text
1 : N
```

Puede regenerarse un reporte manteniendo versiones si se considera
necesario.

------------------------------------------------------------------------

# 14. Claves e índices

Se recomiendan índices sobre:

``` text
Evaluation.evaluation_code
Evaluation.created_at
Evaluation.phase
Evaluation.establishment
Evaluation.service
Evaluation.surface_type

ProcessingConfiguration.version

ProcessingResult.evaluation_id

ImageAsset.evaluation_id

Report.evaluation_id
```

No se optimizará prematuramente con índices que no respondan a consultas
reales.

------------------------------------------------------------------------

# 15. Convenciones de identificadores

Internamente se recomienda UUID.

Ejemplo:

``` text
id = "550e8400-e29b-41d4-a716-446655440000"
```

Para visualización podrá existir un código legible:

``` text
EV-2026-0001
EV-2026-0002
```

El código visible no sustituye la clave interna.

------------------------------------------------------------------------

# 16. Fechas y horas

Backend y base de datos deberán almacenar fechas de manera consistente.

Se recomienda almacenar timestamps en un formato inequívoco y realizar
la presentación local en la interfaz.

No deberán mezclarse silenciosamente fechas sin zona/convención
conocida.

La decisión técnica exacta se implementará en backend y se documentará
en `API_SPEC.md`.

------------------------------------------------------------------------

# 17. Eliminación de registros

Durante el desarrollo inicial no se recomienda eliminación física
automática.

Si se implementa "eliminar" desde interfaz, deberá definirse antes si:

1.  elimina realmente el registro y archivos; o
2.  realiza archivado/eliminación lógica.

Para datos de validación, la eliminación deberá evitar pérdida
accidental de trazabilidad.

Esta operación queda **fuera del baseline funcional inicial** hasta
definir su necesidad.

------------------------------------------------------------------------

# 18. Integridad

Se deberán aplicar claves foráneas.

No deberá existir un `ProcessingResult` sin:

-   evaluación;
-   imagen original;
-   configuración;
-   máscara;
-   conteos válidos.

La eliminación de una configuración utilizada históricamente deberá
impedirse o gestionarse sin romper referencias.

Una configuración utilizada en validación no deberá sobrescribirse.

------------------------------------------------------------------------

# 19. Organización física de archivos

Propuesta:

``` text
data/
├── database/
│   └── smfr.db
│
├── images/
│   ├── originals/
│   │   └── <evaluation_id>/
│   ├── masks/
│   │   └── <evaluation_id>/
│   └── overlays/
│       └── <evaluation_id>/
│
└── reports/
    └── <evaluation_id>/
```

Ejemplo:

``` text
data/images/originals/EV-2026-0001/original.jpg
data/images/masks/EV-2026-0001/mask.png
data/images/overlays/EV-2026-0001/overlay.png
data/reports/EV-2026-0001/report-v1.pdf
```

Los nombres reales deberán sanearse y no depender de texto libre
introducido por el usuario.

------------------------------------------------------------------------

# 20. Datos que NO deben almacenarse como conclusiones

El modelo no deberá incluir por defecto:

``` text
porcentaje_desinfeccion
eficacia_desinfeccion
carga_microbiana
microorganismos_detectados
nivel_contaminacion
superficie_limpia
superficie_sucia
resultado_satisfactorio
resultado_insatisfactorio
riesgo_infeccion
```

Si en investigaciones futuras se incorporan mediciones microbiológicas
independientes, deberán modelarse como datos de otra técnica y no como
transformación directa de FR.

------------------------------------------------------------------------

# 21. Modelo SQL conceptual inicial

Este bloque expresa estructura, no es todavía una migración definitiva.

``` sql
Evaluation(
    id PK,
    evaluation_code UNIQUE,
    created_at,
    updated_at,
    phase,
    status,
    acquisition_source,
    evaluator_name NULL,
    evaluator_role NULL,
    institution NULL,
    establishment NULL,
    service NULL,
    sector NULL,
    area NULL,
    surface_type NULL,
    evaluation_point NULL,
    marker_name NULL,
    comparison_group_id NULL,
    functional_stage NULL,
    notes NULL,
    incidents NULL
)

ProcessingConfiguration(
    id PK,
    version UNIQUE,
    status,
    created_at,
    description NULL,
    color_space NULL,
    channel NULL,
    preprocessing_json NULL,
    segmentation_method NULL,
    segmentation_json NULL,
    morphology_json NULL,
    roi_method NULL,
    roi_config_json NULL,
    software_version NULL,
    notes NULL
)

ImageAsset(
    id PK,
    evaluation_id FK,
    kind,
    file_path,
    file_name,
    mime_type NULL,
    width_px NULL,
    height_px NULL,
    created_at,
    source_image_id FK NULL,
    notes NULL
)

ProcessingResult(
    id PK,
    evaluation_id FK UNIQUE,
    processing_configuration_id FK,
    original_image_id FK,
    mask_image_id FK,
    overlay_image_id FK NULL,
    fluorescent_pixels,
    roi_pixels,
    fr_percent,
    threshold_used NULL,
    processing_time_ms NULL,
    processed_at,
    algorithm_notes NULL
)

ValidationReference(
    id PK,
    evaluation_id FK UNIQUE,
    reference_type,
    fr_reference_percent NULL,
    reference_mask_path NULL,
    domain_description,
    procedure_description,
    created_at,
    notes NULL
)

AcquisitionMetadata(
    id PK,
    evaluation_id FK UNIQUE,
    captured_at NULL,
    camera_model NULL,
    image_format NULL,
    distance_mm NULL,
    geometry_notes NULL,
    illumination_notes NULL,
    ambient_light_notes NULL,
    camera_settings_json NULL,
    electrical_config_notes NULL,
    marker_application_notes NULL,
    removal_notes NULL
)

Report(
    id PK,
    evaluation_id FK,
    file_path,
    generated_at,
    report_version NULL,
    notes NULL
)

DeviceConfiguration(
    id PK,
    device_name,
    device_type,
    host NULL,
    capture_endpoint NULL,
    enabled,
    created_at,
    updated_at,
    notes NULL
)
```

------------------------------------------------------------------------

# 22. Trazabilidad con requisitos

  ---------------------------------------------------------------------------
  Requisito                           Entidad/campo
  ----------------------------------- ---------------------------------------
  SW-RF-01                            `Evaluation`

  SW-RF-02                            `Evaluation`, `AcquisitionMetadata`

  SW-RF-03                            `Evaluation.acquisition_source`,
                                      `ImageAsset`

  SW-RF-04                            `Evaluation.acquisition_source`,
                                      `ImageAsset`

  SW-RF-05                            `ImageAsset.kind=ORIGINAL`

  SW-RF-06                            `ProcessingConfiguration.roi_*`

  SW-RF-07 a 10                       `ProcessingConfiguration`

  SW-RF-11                            `ProcessingResult`

  SW-RF-12                            `ImageAsset`, `ProcessingResult`

  SW-RF-14                            todas las entidades persistentes

  SW-RF-15                            `Evaluation` + relaciones

  SW-RF-17                            `Report`

  SW-RF-18/19                         `ProcessingConfiguration`

  SW-RF-20                            `ProcessingResult.processing_time_ms`

  SW-RF-21                            `Evaluation.phase`

  SW-RF-22                            claves foráneas

  SW-RF-23                            `DeviceConfiguration`

  SW-DATA-08                          `ValidationReference`

  SW-VAL-02/03                        `ProcessingResult` +
                                      `ValidationReference`

  SW-VAL-04                           múltiples `Evaluation` bajo
                                      condición/protocolo documentado
  ---------------------------------------------------------------------------

------------------------------------------------------------------------

# 23. Decisiones pendientes

Antes de crear migraciones definitivas se deberá revisar en
`API_SPEC.md`:

-   campos mínimos del formulario;
-   formato exacto de identificadores;
-   estrategia de timestamps;
-   formatos de imagen admitidos;
-   tamaño máximo de archivo;
-   comportamiento ante reprocesamiento;
-   política de edición después de procesar;
-   política de eliminación/archivado;
-   campos exactos de adquisición después del cierre de Fase I.

Estos pendientes no impiden diseñar la API base.

------------------------------------------------------------------------

# 24. Regla para OpenCode

OpenCode no deberá crear automáticamente tablas adicionales para:

-   usuarios/autenticación compleja;
-   roles administrativos;
-   cloud sync;
-   telemetría avanzada;
-   puntuaciones de limpieza;
-   diagnósticos;
-   umbrales;
-   microorganismos;
-   inventario hospitalario.

Si durante implementación aparece una necesidad real, deberá
actualizarse primero este documento o registrarse explícitamente la
decisión.

------------------------------------------------------------------------

## 25. Criterio de aceptación del modelo

El modelo será adecuado para v1 si permite responder de forma trazable:

1.  ¿Qué evaluación produjo este resultado?
2.  ¿Qué imagen original fue procesada?
3.  ¿Qué ROI/configuración se utilizó?
4.  ¿Cuántos píxeles fluorescentes y de ROI fueron contados?
5.  ¿Cuál fue FR?
6.  ¿Qué máscara corresponde a ese FR?
7.  ¿La evaluación era desarrollo, validación o demostración?
8.  ¿Qué referencia independiente correspondía, si era validación?
9.  ¿Qué versión del procesamiento produjo el resultado?
10. ¿Puede recuperarse posteriormente sin reinterpretarlo como
    desinfección?

------------------------------------------------------------------------

**Siguiente documento:** `API_SPEC.md`
