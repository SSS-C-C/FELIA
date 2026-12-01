# SMFR — Guardado local de evaluaciones (experimental)

1. Ejecuta el backend y frontend como de costumbre (FastAPI puerto 8000 y Vite puerto 5173).
2. Completa Información, captura ANTES/DESPUÉS, analiza y revisa el resultado.
3. Pulsa **Guardar evaluación →**. La aplicación confirma el ID y abre el paso 5.
4. Consulta **Historial** para abrir evaluaciones y **Reportes** para volver a descargar el PDF.
5. Los datos se almacenan en `PROTOTIPO2/data/database/smfr.db` (tabla `saved_evaluations`) y las evidencias en `PROTOTIPO2/data/saved_evaluations/<id>/`.

**Importante:** No borres ni reemplaces la carpeta `data/` al actualizar el proyecto. Haz una copia de seguridad antes de cambiar de versión. Si ya tienes datos en una versión anterior, conserva su carpeta `data/` y cópiala al proyecto actualizado con el backend detenido.

**Alcance:** La comparación sigue siendo experimental. No se valida eficacia microbiológica. El historial y reportes anteriores de demostración se sustituyeron por registros reales; el dashboard puede conservar datos de demostración independientes.
