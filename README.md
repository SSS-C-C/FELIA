# FELIA

Aplicación local para evaluar fluorescencia residual mediante fotografías
pareadas ANTES / DESPUÉS, con interfaz React, API FastAPI y adquisición
opcional desde ESP32-CAM.

## Requisitos

- Python 3.10 o posterior
- Node.js y npm
- ESP32-CAM AI-Thinker + OV2640 (opcional)

## Inicio en Windows

1. Crea y configura el entorno del backend:

   ```powershell
   cd backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

2. Edita `backend/.env` y configura la IP actual de la cámara en
   `SMFR_ESP32_HOST`. Sin cámara, puedes dejar el host sin configurar y subir
   fotografías desde la interfaz.
3. En una terminal, desde `backend`, inicia la API:

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8011
   ```

4. En otra terminal inicia la interfaz:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

5. Abre <http://127.0.0.1:5174>.

También se pueden usar `INICIAR_BACKEND_FELIA.bat` e
`INICIAR_FRONTEND_FELIA.bat` en Windows.

## Datos locales

Las bases SQLite, las evaluaciones guardadas, sus imágenes y los borradores
se almacenan bajo `data/` y no se incluyen en Git. Cada instalación crea sus
propios datos.

Consulta [INICIO_RAPIDO.md](./INICIO_RAPIDO.md) y la carpeta [docs](./docs)
para más detalles sobre firmware, arquitectura, API y pruebas.
