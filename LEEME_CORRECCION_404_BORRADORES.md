# FELIA — corrección de HTTP 404 y gestión de borradores

## Cambios
- Se agregó **Mis borradores** al menú lateral y la ruta `/borradores`.
- Desde allí se pueden **abrir, editar, continuar y eliminar** evaluaciones incompletas.
- Se agregó un acceso visible al guardado de borradores en **Nueva evaluación** y al listado desde Dashboard.
- La aplicación muestra qué ruta falta cuando ocurre HTTP 404.
- Los borradores recuperados conservan el tipo de imagen JPEG o PNG.
- Se completó la compatibilidad de `/api/device/preview` con la API anterior.
- Verificación en el entorno de desarrollo: 102 pruebas de backend aprobadas y TypeScript sin errores.

## IMPORTANTE: para que funcione debes reemplazar y reiniciar AMBOS servidores
1. Descomprime este ZIP en **una carpeta nueva**, por ejemplo `C:\FELIA_CORREGIDA`. No mezcles archivos con versiones anteriores.
2. Cierra las terminales previas que ejecutaban FastAPI y Vite. Si mantienes el backend viejo en el puerto 8000, seguirá respondiendo HTTP 404.
3. En una terminal de Windows (ubicada dentro de la nueva carpeta `PROTOTIPO2`):
   ```bat
   cd backend
   py -m pip install -r requirements.txt
   py -m uvicorn app.main:app --reload --port 8000
   ```
4. En otra terminal (también desde la nueva carpeta `PROTOTIPO2`):
   ```bat
   cd frontend
   npm ci
   npm run dev
   ```
5. Abre `http://localhost:5173` y entra a **Mis borradores**.

## Diagnóstico del HTTP 404
- Visita en el navegador `http://127.0.0.1:8000/api/drafts`.
- **Respuesta correcta:** una lista JSON (`[]` si todavía no guardaste nada).
- **HTTP 404:** probablemente está corriendo un backend antiguo o distinto. Detén todos los procesos antiguos en el puerto 8000 y ejecuta el backend desde esta carpeta.
- **No se puede abrir la dirección:** FastAPI no está iniciado o está en otro puerto.
- Puedes comprobar todas las rutas actuales en `http://127.0.0.1:8000/docs`.

## Almacenamiento de borradores
Los borradores se guardan en `PROTOTIPO2/data/drafts`, dentro de la instalación cuyo backend esté activo. Si tenías borradores en una carpeta anterior y deseas conservarlos, tras cerrar los servidores puedes copiar **solo** los archivos `.json` de la antigua `data/drafts` a la nueva `data/drafts`.

**No borres ni sobrescribas** la base de datos o las imágenes de tus evaluaciones definitivas. Si vas a migrarlas, respalda previamente toda la carpeta `data` original y conserva su estructura.

## Límite metodológico
La reducción de fluorescencia es un indicador óptico, no una demostración de eficacia microbiológica de la desinfección. El redimensionamiento de imágenes no corrige por sí mismo diferencias de perspectiva o encuadre.
