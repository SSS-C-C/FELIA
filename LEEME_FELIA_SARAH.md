# FELIA — Identidad y segmentación cromática experimental

**Marca:** FELIA · Sistema de evaluación de fluorescencia residual.  
**Créditos en PDF:** Desarrollado por: Sarah Chavez.  
**Diseño:** paleta amatista, lavanda y detalles verdes, wordmark sin imagen externa.

## Cambio del procesamiento

Al seleccionar gel verde o naranja, la comparación combina un umbral Otsu calculado en ANTES y reutilizado en DESPUÉS con una máscara cromática HSV que excluye blancos y grises de baja saturación.

Parámetros experimentales iniciales (OpenCV H 0–179, S 0–255):
- Verde: H 35–90, S >= 65.
- Naranja: H 5–28, S >= 65.

**No son rangos validados para las formulaciones ni la iluminación del laboratorio**. Pueden excluir fluorescencia tenue o clasificarse equivocadamente superficies coloreadas. Hay que verificar con imágenes anotadas y referencias independientes, sin cambiar silenciosamente la metodología validada en la tesis. Las máscaras continúan siendo exploratorias, no medición microbiológica.

## Instalación

Se mantienen `INICIAR_BACKEND_FELIA.bat` y `INICIAR_FRONTEND_FELIA.bat`, así como los puertos 8011 y 5174. No borres la carpeta de datos previa. Detén ambos servidores y ábrelos desde la nueva carpeta.
