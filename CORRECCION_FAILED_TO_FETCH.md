# Corrección de captura ANTES/DESPUÉS

Se corrigió el descarte prematuro del `blob:` URL de la captura ANTES. La imagen ANTES debe seguir accesible cuando se toma DESPUÉS y al analizar.

## Prueba
1. Reinicia frontend (`npm run dev`) y backend (`python -m uvicorn app.main:app --reload`).
2. Abre `http://localhost:8000/docs` y comprueba que aparezca `POST /api/processing/compare`.
3. En `http://localhost:5173`, captura ANTES y DESPUÉS, y pulsa Analizar evaluación.
4. Por defecto no se exige elegir canales: se utiliza GRAY + ROI completa + Otsu experimental. Los parámetros manuales se encuentran en Ajustes técnicos.
5. Si aparece un error, abre F12 > Red/Network y revisa `/api/processing/compare` y el registro de FastAPI.

**Nota:** Esta corrección no valida la identificación del marcador fluorescente; Otsu sigue siendo una prueba por intensidad.
