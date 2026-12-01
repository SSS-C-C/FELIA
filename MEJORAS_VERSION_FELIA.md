# SMFR / FELIA — mejoras del prototipo

## Indicador principal

Reducción relativa de fluorescencia = 100 × (FR_ANTES − FR_DESPUÉS) / FR_ANTES, para FR_ANTES > 0. FR es el porcentaje de píxeles clasificados en la región de interés. El cálculo usa exactamente el mismo umbral Otsu (obtenido de ANTES) en ambas fotografías.

El porcentaje NO mide eliminación de microorganismos, cumplimiento de desinfección ni eficacia microbiológica. No se aplican puntos de corte o categorías de aprobación sin validación experimental.

## Flujo nuevo

1. Datos: establecimiento, área, lugar, superficie, operador, observaciones y color de gel (verde/naranja).
2. ANTES: previsualización por fotogramas ESP32-CAM, captura o importación, confirmación obligatoria.
3. DESPUÉS: opciones equivalentes y confirmación obligatoria. Misma posición y condiciones ópticas recomendadas.
4. Revisión de fotografías, identidad del gel y metadatos.
5. Resultado: indicador principal, FR antes/después, evidencias (original, máscara, superposición), recomendación descriptiva y PDF.

Guardar borrador almacena fotografías y metadatos en `data/drafts` del backend; estos borradores no se mezclan con evaluaciones definitivas.

## Automatización de color: limitación importante

La selección verde utiliza canal G y naranja canal R (RGB), con Otsu calculado en la imagen ANTES y aplicado a ambas. Este es un detector colorimétrico exploratorio, **no una segmentación espectral validada**. Reflejos, fondos similares, exposición y saturación pueden alterar la clasificación. Se requieren imágenes de referencia de laboratorio Marie Curie, condiciones controladas y pruebas con ambos geles para confirmar sensibilidad y concordancia. Actualmente se utiliza ROI de imagen completa; verificar que la fotografía recorte o encuadre únicamente el área comparable. No ajustar brillo/contraste de los originales para el cálculo experimental.

## Ejecución

Backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`.
Frontend: `cd frontend && npm ci && npm run dev`.
Configura el host real en `backend/.env` tomando `.env.example` como referencia. Si no hay ESP32-CAM, la adquisición por fotografía cargada sigue disponible con backend operativo.

El ZIP no incluye `.env` privado, datos previos ni `node_modules`. Ejecutar tests: `cd backend && PYTHONPATH=. pytest -q`. La suite heredada incluye una prueba antigua que espera `/api/device/preview`, ruta no implementada en el API del ZIP de origen; esa prueba seguirá fallando hasta ajustar el contrato heredado.

## Verificaciones realizadas

- Comprobación TypeScript (`tsc --noEmit`): aprobada.
- Pruebas de regresión nuevas para ambos colores y recuperación de borradores: 2 aprobadas.
- Suite original + nuevas: 98 aprobadas, 1 fallo heredado sobre `/api/device/preview`.
- Generación de bundle Vite: no comprobada en este entorno porque el `node_modules` incluido en el ZIP original carece de la dependencia binaria Rollup para Linux. Se recomienda `npm ci` en el equipo de destino.

## Próximos pasos de validación

- Contrastar la máscara de los dos colores con anotaciones manuales de referencia.
- Evaluar variación por luz UV, distancia, encuadre, reflejos y tipo de superficie.
- Estimar repetibilidad entre capturas y verificar que la ROI sea estable en ANTES y DESPUÉS.
- Documentar criterios de aceptabilidad óptica solo después de la validación.


## Actualización: normalización de resolución en comparación pareada
- Si las fotos ANTES/DESPUÉS tienen distinta resolución pero proporción ancho/alto dentro de 2 %, la imagen DESPUÉS se redimensiona a la resolución de ANTES sin recortes.
- Se conservan las imágenes originales cargadas y se informa la resolución original y el ajuste en la respuesta de análisis.
- Si las proporciones difieren más de 2 %, no se recorta automáticamente: el backend devuelve una explicación legible y requiere nuevo encuadre o una ROI preparada adecuadamente.
- La normalización no equivale a registro geométrico ni prueba que ambas imágenes correspondan al mismo campo visual. Deben validarse posición, escala e iluminación en el protocolo.
- Se muestran los mensajes `detail` del backend en el frontend, en lugar del genérico HTTP 422.
