# FELIA — preparación automática de fotografías de dimensiones distintas

- Ahora `/api/processing/compare` acepta pares con distinta resolución e incluso distinta proporción (4:3, 16:9, cuadrada, etc.).
- Toma la resolución ANTES como lienzo de análisis y ajusta DESPUÉS conservando la relación de aspecto; si sobran franjas se rellenan para visualización, pero **no entran en el denominador de FR**.
- ROI común: intersección de la ROI original con los píxeles reales de DESPUÉS. El umbral Otsu se calcula una sola vez sobre la imagen ANTES dentro de esa ROI común, y se reutiliza para DESPUÉS.
- Se registran resoluciones de entrada, resolución final, método, zona válida e información de advertencia.
- **Advertencia científica**: igualar la geometría del archivo no alinea dos superficies distintas. Cuando la perspectiva, la distancia, el encuadre o la iluminación cambian, el indicador no puede considerarse una medición válida de reducción sin un protocolo de alineación/ROI adecuado. No equivale a eficacia microbiológica.

## Instalación

1. Descomprime el ZIP completo en una carpeta nueva.
2. Detén backend y frontend anteriores (Ctrl+C).
3. Desde `backend`: `py -m pip install -r requirements.txt` y `py -m uvicorn app.main:app --reload --port 8000`.
4. Desde `frontend`: `npm ci` y `npm run dev`.
5. Revisa `http://127.0.0.1:8000/docs` y confirma la ruta `POST /api/processing/compare`.
6. No borres la carpeta `data` de instalaciones anteriores. Haz una copia de seguridad antes de migrar tus evaluaciones.

Si todavía dice «Las dos imágenes deben tener igual resolución», estás ejecutando otra versión del programa o una ruta antigua. El backend de este ZIP ya no emite ese mensaje en su endpoint de comparación.
