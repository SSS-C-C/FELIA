# SMFR — Comparación experimental ANTES/DESPUÉS

1. Inicia backend y frontend siguiendo `INICIO_RAPIDO.md`.
2. En Nueva evaluación registra los datos, captura **ANTES** tras aplicar el marcador y antes de limpiar.
3. Limpia la superficie y captura **DESPUÉS** sin cambiar la geometría, iluminación ni la ROI.
4. Continúa a procesamiento. Selecciona la misma ROI para las dos imágenes; prueba inicialmente Grises/Otsu.
5. Pulsa **Analizar evaluación**. Se muestran las dos máscaras, FR antes, FR después y reducción relativa del área clasificada.

## Alcance y limitaciones

- Otsu es un candidato de segmentación por intensidad, NO un detector específico de fluorescencia. El cálculo aún no está validado.
- Se obtiene un único umbral a partir de la imagen ANTES y se reutiliza en DESPUÉS. Esto no resuelve diferencias de exposición, iluminación ni movimiento entre capturas.
- El resultado de reducción puede ser negativo si el área clasificada aumenta.
- Si el área inicial es cero, la reducción relativa es indefinida y no se muestra un número.
- Las imágenes no se guardan permanentemente; al recargar se pierden.
- No hay inferencia de desinfección microbiológica.
- Para imágenes reales: excluir manos, reflejos y áreas externas a la superficie, y revisar manualmente ambas máscaras.
