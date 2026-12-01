# REQUIREMENTS.md

**Proyecto:** PROTOTIPO\
**Sistema:** Sistema de Monitoreo de Fluorescencia Residual (SMFR)\
**Versión:** 0.1 --- Especificación base de software\
**Fuente principal:** tesis vigente `Postulacion (25).pdf`, secciones
3.4, 3.5 y Marco Metodológico.\
**Fuente visual complementaria:** `DESIGN.md` y `tokens.css`.

> **Regla de precedencia:** la tesis y la metodología gobiernan el
> comportamiento científico. `DESIGN.md` y `tokens.css` gobiernan la
> presentación visual únicamente cuando no contradicen los requisitos
> científicos.

## 1. Propósito y alcance

El software forma parte del prototipo optoelectrónico para monitoreo de
limpieza mediante cuantificación de fluorescencia residual. Debe
integrar adquisición/recepción de imágenes, procesamiento digital,
cuantificación, visualización, almacenamiento, trazabilidad y reporte.

La magnitud óptica principal es el porcentaje de fluorescencia residual
**FR (%)** dentro de una región de interés (ROI).

El software **no mide directamente** desinfección microbiológica, carga
microbiana, presencia o ausencia de microorganismos, eficacia biocida ni
porcentaje de desinfección.

## 2. Reglas metodológicas obligatorias

**MR-01 --- Resultado óptico.** FR representa exclusivamente la
proporción de píxeles de la ROI clasificados como fluorescentes.

**MR-02 --- Fórmula.**
`FR (%) = (N_píxeles_fluorescentes / N_píxeles_ROI) × 100`.

**MR-03 --- Complemento.** Si se muestra `100 − FR`, deberá denominarse
únicamente **superficie sin fluorescencia detectable/clasificada dentro
de la ROI**. Nunca porcentaje de limpieza, desinfección o eficacia.

**MR-04 --- Sin umbrales arbitrarios.** No se asignarán automáticamente
categorías limpio/sucio, contaminado/no contaminado,
satisfactorio/insatisfactorio, aprobado/reprobado o desinfectado/no
desinfectado. No habrá semáforos de FR sin justificación experimental
documentada.

**MR-05 --- Separación experimental.** Los registros usados para
configurar el algoritmo deberán distinguirse de los registros
posteriores de validación técnica.

**MR-06 --- Configuración trazable.** Toda evaluación procesada deberá
vincularse con una versión identificable de la configuración de
procesamiento.

**MR-07 --- Repetibilidad.** Reprocesar el mismo archivo no constituye
repetibilidad experimental. Esta se evalúa entre adquisiciones
independientes bajo condiciones estandarizadas.

**MR-08 --- Referencia.** El error de cuantificación deberá compararse
con una referencia independiente de la misma magnitud y dominio. ATP,
cultivos microbiológicos e inspección visual no son valores verdaderos
directos de FR.

## 3. Requisitos funcionales de software

### SW-RF-01 --- Crear evaluación

El sistema deberá crear una evaluación con identificador único y
permitir asociarle fecha/hora, fase experimental y metadatos
pertinentes.\
**Verificación:** crear evaluaciones consecutivas y comprobar que no se
sobrescriben.

### SW-RF-02 --- Registrar metadatos

El sistema deberá almacenar los metadatos realmente necesarios para el
protocolo: evaluador cuando corresponda, institución/establecimiento,
servicio/sector/área, superficie o punto evaluado, marcador, condiciones
documentables y observaciones/incidencias.\
**Restricción:** los campos propuestos por Stitch no son automáticamente
requisitos científicos.

### SW-RF-03 --- Recibir imagen desde ESP32-CAM

El software deberá poder recibir una imagen digital proveniente del
subsistema ESP32-CAM/OV2640 mediante el mecanismo definido
posteriormente en arquitectura.\
**Verificación:** recibir una captura válida, asociarla a la evaluación
y recuperarla.

### SW-RF-04 --- Importar imagen desde archivo

El software deberá permitir cargar una imagen compatible desde archivo
para desarrollo, pruebas y validación del módulo de procesamiento sin
depender de la cámara en vivo.

### SW-RF-05 --- Conservar imagen original

La imagen adquirida/importada deberá conservarse diferenciada de
máscara, overlay y otros derivados.

### SW-RF-06 --- Gestionar ROI

El software deberá aplicar una ROI válida y documentada. Solo sus
píxeles participarán en el cálculo de FR.\
**Pendiente:** la geometría/procedimiento definitivo de ROI se cerrará
en Fase I.

### SW-RF-07 --- Ejecutar preprocesamiento configurable

El sistema deberá ejecutar las operaciones de preprocesamiento definidas
en la configuración vigente y registrar dicha configuración. Los
parámetros definitivos no se fijan aquí.

### SW-RF-08 --- Representación de color configurable

El sistema deberá soportar la representación/canal seleccionados en Fase
I. HSV es una alternativa prevista, pero no se asumirá automáticamente
que el canal S sea superior.

### SW-RF-09 --- Segmentar fluorescencia

El software deberá clasificar dentro de la ROI píxeles fluorescentes y
no fluorescentes y producir una máscara binaria. El umbralado global
automático de Otsu es la estrategia prevista, sujeta al cierre de
configuración de Fase I.

### SW-RF-10 --- Operaciones morfológicas configurables

El sistema deberá permitir aplicar las operaciones morfológicas que se
definan experimentalmente. Tipo, kernel e iteraciones no deberán fijarse
arbitrariamente ni modificarse silenciosamente durante validación.

### SW-RF-11 --- Calcular FR

El sistema deberá producir como mínimo `fluorescent_pixels`,
`roi_pixels` y `fr_percent`.\
**Verificación:** comprobar el cálculo con una máscara de conteos
conocidos.

### SW-RF-12 --- Visualizar resultado

La aplicación deberá mostrar de forma legible imagen original, ROI,
máscara, overlay cuando corresponda, FR y trazabilidad básica. Los
colores de máscara/overlay no representan grados de limpieza o
desinfección.

### SW-RF-13 --- Mostrar nota de alcance

En resultado y reporte deberá mostrarse una aclaración equivalente a:\
**"Indicador óptico indirecto del proceso de limpieza. El resultado no
constituye una medición microbiológica de desinfección."**

### SW-RF-14 --- Persistir evaluación

El sistema deberá almacenar de forma persistente metadatos, FR,
referencias a artefactos y configuración utilizada.

### SW-RF-15 --- Consultar historial

El usuario deberá poder listar evaluaciones almacenadas y abrir el
detalle de una evaluación específica.

### SW-RF-16 --- Buscar y filtrar

La interfaz podrá buscar y filtrar registros por campos almacenados sin
modificar sus resultados.

### SW-RF-17 --- Generar reporte

El sistema deberá generar un reporte de evaluación con identificación,
fecha/hora, metadatos pertinentes, FR, configuración/versión, imágenes
pertinentes y nota metodológica.\
**Título:**
`Reporte de evaluación de fluorescencia residual en superficie`.\
No usar `Reporte de evaluación de desinfección`.

### SW-RF-18 --- Registrar configuración de procesamiento

Deberá existir un registro identificable de configuración que incluya
los parámetros que finalmente afecten FR: ROI, representación/canal,
preprocesamiento, segmentación, morfología y versión.

### SW-RF-19 --- Versionar configuración

Las configuraciones de desarrollo y validación deberán diferenciarse. Se
propone `DEV-*` durante Fase I y `VALIDATION-*` tras el cierre; la
nomenclatura puede cambiar sin alterar el principio.

### SW-RF-20 --- Registrar tiempo de procesamiento

El sistema deberá poder medir y registrar el tiempo del tramo
computacional definido. No se establece un tiempo máximo aceptable.

### SW-RF-21 --- Registrar fase experimental

Los registros deberán poder distinguir al menos
`desarrollo/configuración`, `validación técnica` y
`demostración funcional`.

### SW-RF-22 --- Integridad de artefactos

Imagen original, ROI, máscara, overlay, FR, metadatos y configuración
deberán permanecer vinculados a la misma evaluación.

### SW-RF-23 --- Estado básico del dispositivo

Al integrarse ESP32-CAM, la aplicación deberá informar disponibilidad
para la operación requerida. Esto **no** obliga a implementar FPS, RSSI,
batería, streaming continuo o telemetría avanzada.

### SW-RF-24 --- Nueva evaluación sin sobrescritura

El sistema deberá permitir iniciar una nueva evaluación conservando las
anteriores.

## 4. Requisitos no funcionales

**SW-RNF-01 --- Exactitud computacional.** El cálculo de FR deberá
corresponder exactamente a los conteos de máscara y ROI. Esto no
equivale a exactitud experimental frente a referencia.

**SW-RNF-02 --- Determinismo.** Misma imagen + misma ROI + misma
configuración deberán producir el mismo resultado cuando el algoritmo
sea determinista. No sustituye repetibilidad experimental.

**SW-RNF-03 --- Tiempo de procesamiento.** Deberá poder medirse con
configuración documentada, sin imponer todavía un máximo.

**SW-RNF-04 --- Usabilidad.** La interfaz deberá presentar resultados
con significado óptico claro y evitar interpretación microbiológica.

**SW-RNF-05 --- Confiabilidad operativa.** Fallos de entrada,
procesamiento, persistencia o comunicación no deberán almacenarse como
resultados válidos completos.

**SW-RNF-06 --- Operación local.** La versión inicial deberá funcionar
sin depender de servicios cloud.

**SW-RNF-07 --- Trazabilidad.** Cada resultado deberá identificar
evaluación, imagen original, configuración y fecha/hora.

**SW-RNF-08 --- Mantenibilidad.** La lógica científica deberá estar
desacoplada de interfaz y cámara. Cambiar React o la fuente de imagen no
deberá reescribir la definición de FR.

**SW-RNF-09 --- Testabilidad.** El procesamiento deberá poder probarse
sin iniciar la interfaz ni disponer físicamente de ESP32-CAM.

**SW-RNF-10 --- Portabilidad de despliegue.** La aplicación deberá
instalarse en la computadora destinada al prototipo mediante
procedimiento documentado.

**SW-RNF-11 --- Seguridad semántica.** Un estado visual de éxito nunca
implicará seguridad UV, desinfección, ausencia de microorganismos o
aprobación sanitaria.

**SW-RNF-12 --- Control de cambios.** Cambios en ROI, canal,
preprocesamiento, segmentación, morfología o cálculo durante validación
deberán producir una nueva configuración documentada.

## 5. Requisitos de datos

-   **SW-DATA-01:** identificador único por evaluación.
-   **SW-DATA-02:** conservación diferenciada de imagen original.
-   **SW-DATA-03:** máscara/overlay identificados como derivados.
-   **SW-DATA-04:** almacenar `fluorescent_pixels`, `roi_pixels`,
    `fr_percent`.
-   **SW-DATA-05:** referenciar la configuración usada.
-   **SW-DATA-06:** registrar fase experimental.
-   **SW-DATA-07:** permitir documentar incidencias.
-   **SW-DATA-08:** en Fase II, permitir vincular la referencia
    independiente correspondiente.

## 6. Requisitos para validación

**SW-VAL-01 --- Prueba matemática de FR.** Verificar el módulo con
máscaras de conteo conocido.

**SW-VAL-02 --- Comparación de misma magnitud.** Permitir comparar FR
con referencia independiente equivalente.

**SW-VAL-03 --- Error absoluto.** Permitir calcular `|FR − FR_ref|`;
cuando ambos sean porcentajes, se expresa en puntos porcentuales. No se
fija límite de aceptación.

**SW-VAL-04 --- Repetibilidad.** Los datos deberán permitir analizar
variabilidad entre adquisiciones independientes de una misma condición.
La métrica estadística definitiva se justificará metodológicamente.

**SW-VAL-05 --- Comparación espacial complementaria.** Si existe máscara
de referencia independiente, podrán calcularse métricas espaciales
complementarias; no sustituyen la evaluación principal de FR.

**SW-VAL-06 --- Correlación no obligatoria.** Pearson, R² u otras
asociaciones no son requisitos obligatorios ni sustituyen error y
repetibilidad.

## 7. Reglas de interfaz

-   **UI-RULE-01:** mostrar FR como
    `Porcentaje de fluorescencia residual`.
-   **UI-RULE-02:** nunca mostrar `100 − FR` como desinfección, eficacia
    o porcentaje de limpieza.
-   **UI-RULE-03:** no usar verde/amarillo/rojo para clasificar FR como
    bueno/malo.
-   **UI-RULE-04:** success/warning/error de `tokens.css` se reservan
    para estados técnicos/operativos.
-   **UI-RULE-05:** cifras usadas en mockups deberán identificarse como
    demostrativas, no experimentales.
-   **UI-RULE-06:** durante validación se utilizará una configuración
    identificada y controlada.

## 8. Qué sí se adopta de DESIGN.md / tokens.css

Se adopta como base visual: paleta Deep Slate/Teal/Cyan, fondos claros,
Inter, tipografía monoespaciada para datos técnicos cuando corresponda,
espaciado, radios, sombras, componentes y estados técnicos.

El diseño visual **no puede crear requisitos científicos**.

## 9. Funciones de Stitch NO aprobadas automáticamente

No se convierten en requisitos por aparecer en el diseño:

-   WebSocket obligatorio;
-   FPS;
-   RSSI;
-   porcentaje de batería;
-   streaming continuo;
-   captura en ráfaga;
-   hashes visibles;
-   "calibración de cero";
-   telemetría avanzada;
-   cloud;
-   MQTT;
-   automatismos no definidos para iluminación.

Podrán evaluarse después mediante decisión de arquitectura/control de
cambios.

## 10. Arquitectura objetivo compatible

-   Frontend: React + TypeScript.
-   Backend: Python + FastAPI.
-   Procesamiento: OpenCV + NumPy.
-   Persistencia inicial: SQLite + archivos locales.
-   Reportes: ReportLab.
-   Adquisición: ESP32-CAM/OV2640.
-   Firmware: C++/Arduino.
-   Comunicación inicial candidata: HTTP/Wi-Fi, a cerrar en
    `ARCHITECTURE.md`.

**La fórmula y lógica científica de FR residirán en
backend/procesamiento, no en React.**

## 11. Trazabilidad inicial con la tesis

  Tesis                                Derivación software
  ------------------------------------ ---------------------
  RF-02 Adquisición de imagen          SW-RF-03, 04, 05
  RF-03 Procesamiento                  SW-RF-06 a 10
  RF-04 Cuantificación                 SW-RF-11
  RF-05 Visualización                  SW-RF-12, 13
  RF-06 Almacenamiento                 SW-RF-14, 15, 22
  RNF-01 Exactitud de cuantificación   SW-VAL-02, 03
  RNF-02 Repetibilidad                 SW-VAL-04
  RNF-03 Tiempo de respuesta           SW-RF-20, SW-RNF-03
  RNF-04 Usabilidad                    SW-RNF-04
  RNF-05 Confiabilidad operativa       SW-RNF-05
  RT-05 Procesamiento                  SW-RF-06 a 11
  RT-07 Gestión de datos               SW-RF-14, 15, 22
  RT-08 Interfaz                       SW-RF-12, 13
  PV-01 Error                          SW-VAL-02, 03
  PV-03 Repetibilidad                  SW-VAL-04
  PV-04 Segmentación                   SW-VAL-05

RF-01/RT-01/RT-02/RT-03/RT-04/RT-09 y parte de RNF-06/RNF-07 pertenecen
también al hardware, óptica, estructura o procedimiento y no deben
transformarse artificialmente en requisitos puramente de software.

## 12. Hallazgo de coherencia en la tesis

La tesis vigente contiene posteriormente otra tabla de requisitos con
identificadores `RF-SW-*` y `RNF-DE-*`. Algunos enunciados son más
cerrados que 3.4/3.5 y el Marco Metodológico: fijan HSV+Otsu, describen
un indicador "asociado al nivel de limpieza", prescriben morfología y
mencionan un límite temporal a definir durante validación.

Por coherencia, **este archivo usa como baseline científico las
secciones 3.4, 3.5 y el Marco Metodológico vigente**, y no copia
silenciosamente esas formulaciones posteriores. Esa sección de la tesis
deberá armonizarse antes de la versión final.

## 13. Pendientes que OpenCode no debe decidir

Durante Fase I siguen pendientes: marcador definitivo; fuente/longitud
de onda; disposición de iluminación; filtrado óptico; geometría; ROI;
representación/canal; preprocesamiento; parámetros de segmentación;
morfología; número de condiciones/repeticiones; referencia
independiente; métricas complementarias y eventuales límites de
aceptación.

OpenCode podrá implementar configurabilidad y trazabilidad, pero **no
decidir esos parámetros científicos por cuenta propia**.

## 14. Regla de implementación

Ningún agente de código deberá cambiar la definición de FR, introducir
un porcentaje de desinfección, interpretar FR como carga microbiana,
crear umbrales clínicos/sanitarios, convertir colores en categorías de
limpieza, modificar silenciosamente el pipeline validado, mezclar
registros de desarrollo y validación, usar mockups como evidencia
experimental o decidir parámetros científicos pendientes.

Cualquier cambio que afecte estos puntos requiere revisión metodológica
y actualización de trazabilidad.

------------------------------------------------------------------------

**Siguiente documento:** `ARCHITECTURE.md`
