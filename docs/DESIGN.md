# Sistema de Diseño SMFR

**Proyecto de Tesis:** *Diseño y validación de prototipo optoelectrónico
para el monitoreo de limpieza como apoyo a la desinfección
hospitalaria*\
**Sistema:** SMFR --- Sistema de Monitoreo de Fluorescencia Residual\
**Documento:** `DESIGN.md`\
**Versión:** `v0.5.0`\
**Documentos normativos del software:** `REQUIREMENTS.md`,
`ARCHITECTURE.md`, `DATA_MODEL.md`, `API_SPEC.md`, `TEST_PLAN.md`,
`TRACEABILITY.md`\
**Tokens de implementación:** `frontend/src/styles/tokens.css`

> **Precedencia:** este documento define presentación, interacción y
> semántica visual. No modifica la metodología de la tesis ni crea
> requisitos científicos. Ante cualquier contradicción, prevalecen la
> tesis vigente y `REQUIREMENTS.md`.

------------------------------------------------------------------------

## 1. Propósito

Definir una interfaz clínica-tecnológica sobria, legible y trazable para
operar el prototipo, registrar evaluaciones, adquirir imágenes,
visualizar el procesamiento y consultar resultados de fluorescencia
residual.

La interfaz debe ayudar al usuario a comprender **qué se midió**, **con
qué configuración** y **a qué evaluación pertenece el resultado**, sin
convertir la presentación visual en una interpretación microbiológica o
sanitaria.

------------------------------------------------------------------------

## 2. Principios obligatorios

### 2.1 Neutralidad del resultado

La magnitud principal es:

**FR (%) --- Porcentaje de fluorescencia residual**

Se define como la proporción de píxeles de la ROI clasificados como
fluorescentes.

La interfaz no utilizará:

-   limpio / sucio;
-   contaminado / no contaminado;
-   satisfactorio / insatisfactorio;
-   aprobado / reprobado;
-   desinfectado / no desinfectado;
-   porcentaje de desinfección;
-   carga microbiana inferida desde FR.

No se utilizarán semáforos verde/amarillo/rojo para interpretar FR.

### 2.2 Alcance visible

En la vista de resultado y en el reporte deberá aparecer una nota
equivalente a:

> **Indicador óptico indirecto del proceso de limpieza. El resultado no
> constituye una medición microbiológica de desinfección.**

### 2.3 Estados técnicos ≠ resultados analíticos

Los colores `success`, `warning` y `error` se reservan para estados
reales de la aplicación, comunicación, dispositivo y pipeline.

Ejemplos válidos:

-   backend disponible;
-   ESP32-CAM disponible;
-   captura completada;
-   archivo no soportado;
-   error de procesamiento;
-   reporte generado.

Un estado técnico exitoso nunca significa que una superficie esté limpia
o desinfectada.

### 2.4 Trazabilidad antes que decoración

La interfaz priorizará:

-   ID de evaluación;
-   fecha/hora;
-   fase experimental;
-   imagen original;
-   ROI;
-   máscara;
-   overlay;
-   FR;
-   conteos de píxeles;
-   configuración/versionado;
-   observaciones.

No se mostrarán métricas técnicas ficticias solo para hacer la interfaz
"más instrumental".

------------------------------------------------------------------------

## 3. Identidad visual

La identidad existente se conserva porque es compatible con el carácter
biomédico y metrológico del proyecto.

### 3.1 Paleta base

  ---------------------------------------------------------------------------------
  Token                                                HEX Uso
  --------------------------- ---------------------------- ------------------------
  `color-primary`                                `#1e293b` estructura, header,
                                                           acción principal

  `color-primary-hover`                          `#0f172a` hover primario

  `color-secondary`                              `#0e7490` foco, paso activo,
                                                           controles instrumentales

  `color-secondary-hover`                        `#155e75` hover secundario

  `color-accent`                                 `#0284c7` ROI, selección y datos
                                                           ópticos neutros

  `color-accent-light`                           `#38bdf8` detalles visuales

  `color-background`                             `#f8fafc` fondo global

  `color-surface`                                `#ffffff` cards y paneles

  `color-surface-subtle`                         `#f1f5f9` inputs y áreas
                                                           secundarias

  `color-surface-highlight`                      `#eff4ff` selección activa

  `color-border`                                 `#e2e8f0` bordes

  `color-border-subtle`                          `#cbd5e1` inputs/divisores

  `color-border-focus`                           `#0e7490` foco accesible

  `color-text-primary`                           `#0f172a` texto/cifras principales

  `color-text-secondary`                         `#64748b` texto secundario

  `color-text-muted`                             `#94a3b8` placeholders/metadatos
                                                           débiles

  `color-text-inverse`                           `#ffffff` texto sobre fondo oscuro
  ---------------------------------------------------------------------------------

### 3.2 Estados técnicos

  ------------------------------------------------------------------------------
  Token                                             HEX Uso permitido
  ------------------------ ---------------------------- ------------------------
  `color-status-info`                         `#0284c7` información
                                                        técnica/trazabilidad

  `color-status-success`                      `#059669` operación técnica
                                                        completada/dispositivo
                                                        disponible

  `color-status-warning`                      `#d97706` advertencia técnica real

  `color-status-error`                        `#dc2626` error de archivo,
                                                        comunicación,
                                                        procesamiento o
                                                        persistencia
  ------------------------------------------------------------------------------

Se conservan también sus fondos suaves definidos en `tokens.css`.

**No se asignará `warning` a FR alto ni `success` a FR bajo.**

------------------------------------------------------------------------

## 4. Tipografía

### Inter

Uso general:

-   navegación;
-   títulos;
-   formularios;
-   botones;
-   textos explicativos;
-   tablas.

### JetBrains Mono / Fira Code / ui-monospace

Uso técnico selectivo:

-   FR;
-   conteo de píxeles;
-   ID de evaluación;
-   versión de configuración;
-   dirección IP;
-   umbral calculado cuando corresponda;
-   tiempo de procesamiento.

No se utilizará monospace indiscriminadamente.

### Escala

  Nivel                  Tamaño   Peso Uso
  ----------------- ----------- ------ --------------------
  Display Metric          32 px    700 FR
  Title Primary           20 px    700 título de pantalla
  Title Secondary         16 px    600 tarjetas/secciones
  Section Header          12 px    700 agrupaciones
  Body                    14 px    400 contenido
  Body Medium             14 px    500 etiquetas
  Caption                 12 px    400 ayuda/notas
  Technical           11--12 px    500 datos técnicos

------------------------------------------------------------------------

## 5. Espaciado, radios y sombras

Se conserva la cuadrícula base de 4 px de `tokens.css`.

### Espaciado

``` text
4 / 8 / 12 / 16 / 20 / 24 / 32 px
```

### Radios

``` text
3 / 4 / 6 / 8 / 12 px
```

`radius-full` queda reservado para indicadores circulares, stepper y
chips cuando corresponda.

### Sombras

Las sombras serán discretas. `shadow-sm` será el nivel habitual para
cards. `shadow-md` se reservará para overlays/modales o elementos
realmente elevados.

------------------------------------------------------------------------

## 6. App shell y navegación

### 6.1 Desktop-first

La aplicación se diseña principalmente para computadora de laboratorio.

Debe adaptarse a tablet.

En móvil se prioriza consulta; no se asume que todas las operaciones
experimentales deban ejecutarse cómodamente desde un teléfono.

### 6.2 Navegación principal

La navegación estable será:

``` text
Dashboard
Nueva evaluación
Historial
Reportes
Configuración
```

**Procesamiento no será un módulo principal separado.** Forma parte del
flujo de `Nueva evaluación`.

### 6.3 Estructura recomendada

En escritorio se prefiere navegación lateral persistente o compacta
junto con header superior.

No se establece una barra inferior como patrón obligatorio. Puede
utilizarse únicamente en breakpoints pequeños si mejora la navegación.

### 6.4 Header

Debe mostrar de manera sobria:

``` text
SMFR
Sistema de Monitoreo de Fluorescencia Residual
```

La versión mostrada deberá corresponder a la versión real del software.
No se fijará `v0.4.2` como badge permanente.

------------------------------------------------------------------------

## 7. Flujo "Nueva evaluación"

El flujo guiado consta de cinco pasos:

``` text
1. Información
2. Adquisición
3. Procesamiento
4. Resultado
5. Guardar
```

El stepper representa progreso de la operación, no calidad de la
superficie.

### 7.1 Paso 1 --- Información

Mostrar únicamente campos soportados por el modelo de datos/protocolo.

Base:

-   evaluador;
-   rol/cargo;
-   institución;
-   establecimiento;
-   servicio;
-   sector/área;
-   tipo de superficie;
-   punto de evaluación;
-   marcador, cuando corresponda;
-   fase experimental;
-   observaciones/incidencias.

Los campos podrán ser opcionales según el protocolo. El diseño no debe
inventar obligatoriedad.

### 7.2 Paso 2 --- Adquisición

Debe permitir dos fuentes:

**ESP32-CAM** - estado técnico de disponibilidad; - vista previa/captura
cuando la integración lo permita; - capturar; - repetir captura.

**Archivo** - seleccionar/cargar imagen; - validar formato; - mostrar
vista previa.

No son requisitos de v1:

-   FPS;
-   RSSI;
-   batería;
-   streaming continuo;
-   WebSocket;
-   captura en ráfaga;
-   telemetría avanzada.

### 7.3 Paso 3 --- Procesamiento

Debe permitir visualizar:

-   original;
-   ROI;
-   máscara;
-   overlay;
-   configuración identificada;
-   estado del procesamiento.

Durante desarrollo podrán existir controles de configuración
autorizados.

Durante validación con configuración congelada, la interfaz debe
priorizar lectura/trazabilidad y evitar cambios silenciosos.

No se presentará un botón **"Calibrar cero"** mientras no exista un
procedimiento metodológico y funcional que lo defina.

No se mostrará una alerta automática de **"luz parásita"** mientras no
exista una medición/criterio implementado que la sustente.

### 7.4 Paso 4 --- Resultado

Elemento principal:

``` text
FR
24.8 %
```

Cuando se utilice una cifra como `24.8 %` en prototipos visuales, deberá
marcarse como **dato demostrativo/mockup**.

Texto de apoyo:

> Proporción de píxeles de la ROI clasificados como fluorescentes.

Datos secundarios permitidos:

-   píxeles fluorescentes;
-   píxeles de ROI;
-   umbral utilizado, si aplica;
-   tiempo de procesamiento;
-   versión de configuración;
-   ID de evaluación;
-   fecha/hora.

Opcionalmente podrá mostrarse:

``` text
100 − FR
```

solo bajo la etiqueta:

**Superficie sin fluorescencia clasificada dentro de la ROI**

No debe recibir mayor jerarquía que FR.

### 7.5 Paso 5 --- Guardar

Debe confirmar:

-   evaluación;
-   original;
-   resultado;
-   configuración;
-   artefactos derivados;
-   observaciones.

"Guardado correctamente" es un estado técnico `success`.

------------------------------------------------------------------------

## 8. Pantallas

### 8.1 Dashboard

Objetivo: acceso rápido y contexto del sistema.

Puede incluir:

-   total de evaluaciones registradas;
-   evaluaciones recientes;
-   acceso a nueva evaluación;
-   establecimientos/servicios presentes en los datos;
-   actividad reciente.

Si se muestra `FR promedio`, deberá denominarse:

**FR promedio de evaluaciones registradas**

y no interpretarse como desempeño general de limpieza.

No se usarán tarjetas "% limpio", "nivel de desinfección" ni rankings de
establecimientos basados en FR.

### 8.2 Historial

Debe incluir:

-   búsqueda;
-   fecha;
-   fase;
-   establecimiento;
-   servicio;
-   superficie;
-   evaluador cuando exista;
-   tabla/listado;
-   acceso a detalle.

FR puede mostrarse como dato numérico neutral.

### 8.3 Detalle de evaluación

Debe presentar:

-   identificación/metadatos;
-   fase;
-   original;
-   ROI;
-   máscara;
-   overlay;
-   FR;
-   conteos;
-   configuración;
-   observaciones;
-   referencia de validación si corresponde;
-   reporte.

### 8.4 Reportes

Debe funcionar como biblioteca/listado de reportes generados y permitir
acceder a la evaluación asociada.

Título documental:

**Reporte de evaluación de fluorescencia residual en superficie**

### 8.5 Configuración

Secciones previstas:

**Dispositivo** - ESP32-CAM; - host/IP; - disponibilidad; - probar
conexión.

**Adquisición** - parámetros que realmente estén
implementados/documentados.

**Procesamiento** - versión/configuración; - estado `DEVELOPMENT` o
`FROZEN_FOR_VALIDATION`; - parámetros pertinentes.

**Sistema** - versión software; - ubicación/estado de persistencia local
cuando sea útil.

Cloud, MQTT y telemetría avanzada no forman parte de v1.

------------------------------------------------------------------------

## 9. Visores de imagen

Los visores deben priorizar comparación visual y trazabilidad.

### Vistas

``` text
Original
ROI
Máscara
Overlay
```

Pueden utilizar tabs, selector segmentado o grid comparativo según el
espacio disponible.

### ROI

El cyan/accent puede delimitar ROI porque representa una selección
geométrica neutral.

### Máscara

La máscara debe distinguir clasificación fluorescente/no fluorescente
sin codificar "bueno/malo".

### Overlay

El overlay debe ser legible sobre la imagen original y mantener
suficiente contraste.

No se utilizarán colores de estado (`success/error`) para representar el
significado de la máscara.

------------------------------------------------------------------------

## 10. Componentes

### Botón primario

Para una acción principal por contexto:

``` text
Continuar
Capturar
Procesar
Guardar
Generar reporte
```

No todas deben ser primarias simultáneamente.

### Botón secundario

``` text
Volver
Cancelar
Repetir captura
```

### Botón instrumental

Se conserva como estilo visual reutilizable para acciones técnicas
reales, pero su nombre no implica que deban existir "Calibrar cero" o
"Ráfaga".

Ejemplos válidos:

``` text
Probar conexión
Ver configuración
```

### Inputs

Mantener estilos de `tokens.css`, con label visible y ayuda cuando el
significado del campo pueda ser ambiguo.

### Cards

Usar cards para agrupar información, no para convertir cada dato en una
tarjeta métrica.

### Tablas

Mantener encabezados discretos, filas legibles y cifras técnicas en
monospace cuando ayude.

### Badges

Badges permitidos:

``` text
DESARROLLO
VALIDACIÓN TÉCNICA
DEMOSTRACIÓN FUNCIONAL
ESP32-CAM DISPONIBLE
CONFIGURACIÓN CONGELADA
```

El color del badge de fase no representa calidad de resultado.

------------------------------------------------------------------------

## 11. Estados de interfaz

Toda vista que dependa de datos deberá contemplar:

### Loading

Ejemplo: `Procesando imagen…`

### Empty

Ejemplo: `Aún no existen evaluaciones registradas.`

### Error

Ejemplo: `No fue posible procesar la imagen.`

### Offline/dispositivo no disponible

Ejemplo: `No fue posible establecer comunicación con la ESP32-CAM.`

### Success técnico

Ejemplo: `Evaluación guardada correctamente.`

Ningún estado deberá usar lenguaje clínico o microbiológico que el
sistema no mide.

------------------------------------------------------------------------

## 12. Accesibilidad y legibilidad

-   controles principales con altura aproximada mínima de 44 px;
-   foco visible;
-   labels asociados a controles;
-   no depender exclusivamente del color;
-   contraste suficiente;
-   mensajes de error textuales;
-   tablas con encabezados claros;
-   FR acompañado de etiqueta y unidad;
-   responsive sin ocultar información crítica.

------------------------------------------------------------------------

## 13. Contenido y microcopy

### Correcto

``` text
Fluorescencia residual (FR)
Proporción de píxeles de la ROI clasificados como fluorescentes.
Configuración: VALIDATION-1.0
Procesamiento completado.
ESP32-CAM disponible.
```

### Incorrecto

``` text
Nivel de contaminación
Superficie limpia
Desinfección: 75 %
Resultado satisfactorio
Riesgo microbiológico alto
```

------------------------------------------------------------------------

## 14. Elementos retirados o condicionados respecto a v0.4.2

Los siguientes elementos aparecían en el diseño anterior, pero **no
deben implementarse como requisitos de v1 sin respaldo
funcional/metodológico**:

  -----------------------------------------------------------------------
  Elemento anterior                   Decisión v0.5.0
  ----------------------------------- -----------------------------------
  WiFi/WebSocket como pareja          usar estado de comunicación
  obligatoria                         genérico; arquitectura inicial
                                      HTTP/Wi-Fi

  socket conectado                    sustituir por dispositivo/backend
                                      disponible cuando corresponda

  hash de auditoría visible           retirar salvo requisito posterior

  batería baja                        retirar mientras no exista medición
                                      de batería

  luz parásita detectada              retirar mientras no exista
                                      sensor/criterio implementado

  transmisión de tramas/buffer        no asumir streaming

  `Calibrar Cero`                     retirar hasta definir procedimiento
                                      real

  `Ráfaga`                            retirar de v1

  FPS                                 retirar

  RSSI                                retirar

  resolución fija 1600×1200 en UI     mostrar solo resolución real de la
                                      imagen cuando sea útil

  umbral DN como telemetría           mostrar `threshold_used` únicamente
  permanente                          si el método lo produce y aporta
                                      trazabilidad

  retícula de calibración             usar solo si existe procedimiento
                                      geométrico definido

  barra inferior obligatoria          no obligatoria; desktop-first

  visor RAW "a sangre"                no requisito; usar visor apropiado
                                      al flujo
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 15. Relación con `tokens.css`

`tokens.css` seguirá siendo la fuente técnica de variables visuales.

Debe conservar:

-   paleta;
-   tipografía;
-   espaciado;
-   radios;
-   sombras;
-   botones;
-   inputs;
-   cards;
-   tablas;
-   stepper;
-   estados técnicos.

Los comentarios o aliases de `tokens.css` que mencionen específicamente
WebSocket, batería, RSSI, ráfaga, calibración cero o luz parásita
deberán interpretarse como ejemplos históricos de v0.4.2 y conviene
actualizarlos para evitar que OpenCode los convierta en funcionalidad.

------------------------------------------------------------------------

## 16. Implementación React

Importar:

``` ts
import "./styles/tokens.css";
```

o desde el entry point equivalente.

Utilizar directamente:

``` css
color: var(--color-text-primary);
background: var(--color-surface);
```

No es obligatorio incorporar Tailwind. Si se utiliza, debe mapear los
tokens existentes en lugar de crear una segunda paleta incompatible.

Los componentes React consumirán datos desde la API definida en
`API_SPEC.md`.

React no calculará FR ni reproducirá el algoritmo OpenCV.

------------------------------------------------------------------------

## 17. Regla para OpenCode

OpenCode debe considerar este documento como especificación visual y de
interacción, junto con `tokens.css`.

Debe respetar además:

1.  `REQUIREMENTS.md` para comportamiento;
2.  `ARCHITECTURE.md` para separación de capas;
3.  `DATA_MODEL.md` para persistencia;
4.  `API_SPEC.md` para contratos;
5.  `TEST_PLAN.md` para pruebas;
6.  `TRACEABILITY.md` para correspondencia.

Si una pantalla diseñada por Stitch contradice esos documentos, **no
debe copiarse literalmente**. Debe conservarse su identidad visual y
corregirse el comportamiento o contenido conflictivo.

------------------------------------------------------------------------

## 18. Pantallas objetivo para implementación

La primera versión deberá construir estas vistas:

``` text
1. Dashboard
2. Nueva evaluación — Información
3. Nueva evaluación — Adquisición
4. Nueva evaluación — Procesamiento
5. Nueva evaluación — Resultado/Guardar
6. Historial
7. Detalle de evaluación
8. Reportes
9. Configuración
```

Estas vistas constituyen el alcance visual base. Los estados
empty/loading/error forman parte de las mismas pantallas y no cuentan
como módulos nuevos.

------------------------------------------------------------------------

**Estado del documento:** listo para implementación incremental, sujeto
únicamente a cambios metodológicos o funcionales formalmente aprobados.
