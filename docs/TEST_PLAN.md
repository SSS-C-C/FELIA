# TEST_PLAN.md

**Proyecto:** PROTOTIPO --- SMFR\
**Versión:** 0.1\
**Objetivo:** definir pruebas de software y separarlas de la validación
experimental del prototipo.

## 1. Regla fundamental

Una prueba de software demuestra comportamiento del código bajo entradas
conocidas. **No demuestra por sí sola validez experimental, exactitud
del sistema físico, repetibilidad de adquisiciones ni eficacia de
limpieza/desinfección.**

Se distinguen:

``` text
A. Pruebas de software
B. Pruebas de integración
C. Validación técnica experimental
D. Demostración funcional antes/después
```

## 2. Niveles

### Unitarias

Funciones aisladas: FR, validaciones, repositorios y utilidades.

### Integración

API + servicios + SQLite + archivos + procesamiento.

### Sistema

Flujo React → FastAPI → procesamiento → persistencia → reporte.

### Hardware/software

FastAPI ↔ ESP32-CAM.

### Validación técnica

Adquisiciones nuevas con configuración congelada frente a referencia
independiente y análisis de repetibilidad.

## 3. Pruebas obligatorias

  -----------------------------------------------------------------------
  ID                      Prueba                  Resultado esperado
  ----------------------- ----------------------- -----------------------
  T-001                   FR con máscara conocida cálculo matemático
                                                  correcto

  T-002                   ROI sin píxeles válidos rechazo controlado; no
                                                  división por cero

  T-003                   fluorescentes \> ROI    rechazo de datos
                                                  inválidos

  T-004                   misma imagen + misma    mismo resultado
                          config                  determinista

  T-005                   cargar imagen válida    original conservado

  T-006                   archivo inválido        error controlado, sin
                                                  resultado falso

  T-007                   original tras           original permanece sin
                          procesamiento           sobrescritura

  T-008                   máscara/overlay         vinculados a evaluación
                                                  correcta

  T-009                   guardar/reabrir         datos íntegros
                          evaluación              

  T-010                   nueva evaluación        no sobrescribe
                                                  anteriores

  T-011                   configuración           resultado conserva
                          versionada              versión usada

  T-012                   config congelada        no se modifica
                                                  silenciosamente

  T-013                   tiempo procesamiento    valor no negativo y
                                                  registrable

  T-014                   reporte                 coincide con FR
                                                  persistido

  T-015                   historial/filtros       no alteran datos

  T-016                   cámara no disponible    error técnico
                                                  controlado

  T-017                   captura ESP32 válida    imagen asociada
                                                  correctamente

  T-018                   flujo completo          estados avanzan
                                                  coherentemente

  T-019                   error durante proceso   no se marca evaluación
                                                  como procesada

  T-020                   semántica UI/API        no aparece porcentaje
                                                  de desinfección ni
                                                  pass/fail
  -----------------------------------------------------------------------

## 4. Prueba matemática mínima de FR

Casos controlados:

``` text
Caso A:
fluorescent_pixels = 0
roi_pixels = 100
FR = 0 %

Caso B:
fluorescent_pixels = 25
roi_pixels = 100
FR = 25 %

Caso C:
fluorescent_pixels = 100
roi_pixels = 100
FR = 100 %
```

Estos son casos sintéticos de software, no resultados experimentales.

## 5. Procesamiento

Antes de validar experimentalmente deberán existir pruebas que
comprueben:

-   lectura de imagen;
-   aplicación de ROI;
-   producción de máscara;
-   conteo;
-   FR;
-   persistencia;
-   trazabilidad de configuración;
-   determinismo con archivo idéntico.

No se declarará que Otsu, HSV o una operación morfológica son
"correctos" solo porque el código ejecuta sin error.

## 6. API

Con Pytest/FastAPI TestClient o herramienta equivalente se probarán:

-   códigos HTTP;
-   esquemas de entrada/salida;
-   recursos inexistentes;
-   estados inválidos;
-   persistencia;
-   procesamiento;
-   errores controlados.

## 7. Persistencia

Usar una base SQLite temporal para tests.

Comprobar:

-   claves foráneas;
-   recuperación;
-   relación evaluación-imágenes-resultado-configuración;
-   imposibilidad de dejar un resultado huérfano;
-   conservación histórica de configuraciones.

## 8. Reportes

El test verificará que el PDF use datos persistidos y que incluya:

-   identificación;
-   FR;
-   versión/configuración pertinente;
-   imágenes previstas;
-   nota de alcance.

No deberá titularse "Reporte de evaluación de desinfección".

## 9. Integración ESP32-CAM

Secuencia mínima:

``` text
1. verificar disponibilidad;
2. solicitar captura;
3. recibir archivo válido;
4. comprobar lectura;
5. asociar a evaluación;
6. procesar con el mismo pipeline usado para archivos.
```

Una falla Wi-Fi/cámara no debe producir FR ficticio.

## 10. Validación técnica experimental

Esta sección no fija resultados ni umbrales.

Después del cierre de configuración:

### VAL-EXP-01 --- Error de cuantificación

Comparar FR con referencia independiente de la misma magnitud y dominio.

Indicador principal:

``` text
E_abs = |FR - FR_ref|
```

en puntos porcentuales cuando corresponda.

### VAL-EXP-02 --- Repetibilidad

Obtener adquisiciones independientes repetidas bajo condiciones
estandarizadas y analizar dispersión de FR.

El número de repeticiones y estadística final deberán justificarse antes
de Fase II.

### VAL-EXP-03 --- Segmentación espacial complementaria

Si existe máscara independiente fiable, podrán evaluarse discrepancias
espaciales y métricas complementarias.

No sustituye VAL-EXP-01/02.

### VAL-EXP-04 --- Tiempo

Caracterizar tiempo computacional con configuración documentada.

No existe todavía límite máximo de aceptación.

## 11. Separación de datos

``` text
DEVELOPMENT
    → ajuste/configuración

TECHNICAL_VALIDATION
    → adquisiciones nuevas tras congelar configuración

FUNCTIONAL_DEMONSTRATION
    → antes/después de remoción
```

Los datos de desarrollo no serán presentados como única evidencia de
validación de la configuración que ayudaron a ajustar.

## 12. Demostración funcional

Puede mostrar permanencia/remoción del marcador antes/después.

No demuestra directamente:

-   reducción microbiana;
-   desinfección;
-   eficacia biocida;
-   ausencia de microorganismos.

## 13. Evidencias

Cada test ejecutado deberá poder producir, según corresponda:

``` text
ID de prueba
fecha
versión software
configuración
entrada
resultado esperado
resultado observado
PASS/FAIL del test técnico
observaciones
```

`PASS/FAIL` aquí se refiere al **test de software**, nunca a la
superficie evaluada.

## 14. Criterio previo a OpenCode

OpenCode deberá implementar primero pruebas unitarias críticas del
backend, especialmente FR y persistencia, junto con la funcionalidad
correspondiente. No se esperará al final del proyecto para escribir
todas las pruebas.
