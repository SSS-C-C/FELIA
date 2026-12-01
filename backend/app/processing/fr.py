"""Cálculo puro del Fluorescent Ratio (FR).

Esta etapa es una FUNCIÓN PURA: recibe conteos de píxeles ya calculados y
devuelve el porcentaje de fluorescencia. No conoce cámaras, imágenes,
OpenCV, sensores ni el origen de los datos.

Convenciones (explícitas, no inventadas):
- recibe CONTADORES, nunca intensidades ni matrices.
- fluorescent_pixels y roi_pixels son enteros >= 0.
- roi_pixels debe ser > 0 (si la ROI no tiene píxeles válidos → error).
- fluorescent_pixels no puede exceder a roi_pixels (conteo acotado).
- FR = (fluorescent_pixels / roi_pixels) * 100, acotado en [0, 100].

No se aplica aquí ninguna morfología, kernel, umbral ni morfología "sanitaria":
cualquier valor inválido produce un error explícito, nunca un ajuste silencioso.
"""

from app.processing.errors import (
    InvalidRoiForMeasurementError,
    MeasurementValidationError,
)


def compute_fr(fluorescent_pixels: int, roi_pixels: int) -> float:
    """Devuelve el Fluorescent Ratio (%) a partir de conteos de píxeles.

    Parámetros
    ----------
    fluorescent_pixels : int
        Número de píxeles fluorescentes DENTRO de la ROI (ya recortados).
    roi_pixels : int
        Número de píxeles válidos pertenecientes a la ROI (> 0).

    Salida
    ------
    float
        FR = (fluorescent_pixels / roi_pixels) * 100, en el rango [0, 100].

    Errores
    -------
    - MeasurementValidationError si roi_pixels <= 0 o si los conteos son
      negativos o inconsistentes (fluorescent > roi).
    """
    if isinstance(fluorescent_pixels, bool) or isinstance(roi_pixels, bool):
        raise MeasurementValidationError(
            "FR espera conteos enteros, no booleanos."
        )
    if not isinstance(fluorescent_pixels, int) or not isinstance(roi_pixels, int):
        try:
            fluorescent_pixels = int(fluorescent_pixels)
            roi_pixels = int(roi_pixels)
        except (TypeError, ValueError) as exc:
            raise MeasurementValidationError(
                "FR espera conteos enteros; se recibieron valores no numéricos."
            ) from exc

    if fluorescent_pixels < 0:
        raise MeasurementValidationError(
            "fluorescent_pixels no puede ser negativo."
        )
    if roi_pixels <= 0:
        raise InvalidRoiForMeasurementError(
            "roi_pixels debe ser > 0: la ROI debe contener píxeles válidos."
        )
    if fluorescent_pixels > roi_pixels:
        raise MeasurementValidationError(
            "fluorescent_pixels no puede exceder roi_pixels "
            "(el conteo fluorescente debe estar dentro de la ROI)."
        )

    return (fluorescent_pixels / roi_pixels) * 100.0
