"""Etapa MEASURE: contabilización de fluorescencia dentro de la ROI (ETAPA 3).

Reglas (decisiones aprobadas):
- Solo cuentan los píxeles DENTRO de la ROI (la máscara ya debe estar
  recortada a la ROI o se informa un error si hay píxeles fuera).
- La máscara es BOOLEANA: `True` = fluorescente, `False` = no.
  Nunca se interpreta si el foreground es 1 o 255: la etapa trabaja
  exclusivamente con `bool`.
- Se reportan CONTADORES (no intensidades): fluorescent_pixels y roi_pixels.
- El FR se delega a ``compute_fr(cmpute_fr)`` (función pura que recibe conteos).

Aquí NO se realiza ni morfología sanitaria, ni auto-recorte silencioso:
si los tamaños no coinciden o el conteo no es válido, se lanza un error.
"""

import numpy as np

from app.processing.errors import InvalidRoiForMeasurementError
from app.processing.fr import compute_fr

__all__ = ["measure_fluorescent", "FIRST_valid"]


def measure_fluorescent(
    fluorescent_mask: np.ndarray,
    roi_mask: np.ndarray,
) -> dict[str, int | float | None]:
    """Cuenta píxeles fluorescentes DENTRO de la ROI.

    Parámetros
    ----------
    fluorescent_mask : np.ndarray (dtype bool)
        Máscara booleana: True = fluorescente. Debe tener la misma forma que
        ``roi_mask`` y estar alineada espacialmente con la ROI.
    roi_mask : np.ndarray (dtype bool)
        Máscara booleana de la ROI: True = píxel válido perteneciente a la ROI.

    Devuelve
    --------
    dict con:
        - fluorescent_pixels: int (dentro de ROI)
        - roi_pixels: int (píxeles válidos de la ROI; > 0)
        - fr_percent: float
        - fluorescent_outside_roi: int (diagnóstico; debe ser 0)

    Lanza
    -----
    - ValidationError si las máscaras no son booleanas o no coinciden en forma.
    - InvalidRoiForMeasurementError si la ROI no tiene píxeles válidos.
    """
    for name, mask in (("fluorescent_mask", fluorescent_mask), ("roi_mask", roi_mask)):
        if not isinstance(mask, np.ndarray):
            raise InvalidRoiForMeasurementError(
                f"{name} debe ser un ndarray; se recibió {type(mask).__name__}."
            )
        if mask.dtype != np.bool_:
            raise InvalidRoiForMeasurementError(
                f"{name} debe ser de dtype bool; se recibió dtype={mask.dtype}."
            )

    if fluorescent_mask.shape != roi_mask.shape:
        raise InvalidRoiForMeasurementError(
            "Las máscaras deben tener la misma forma; se recibieron "
            f"{fluorescent_mask.shape} y {roi_mask.shape}."
        )

    roi_pixels = int(roi_mask.sum())
    if roi_pixels <= 0:
        raise InvalidRoiForMeasurementError(
            "La ROI no contiene píxeles válidos para la medición."
        )

    in_roi = fluorescent_mask & roi_mask
    fluorescent_pixels = int(in_roi.sum())
    fluorescent_outside_roi = int((fluorescent_mask & ~roi_mask).sum())

    fr_percent = compute_fr(fluorescent_pixels, roi_pixels)

    return {
        "fluorescent_pixels": fluorescent_pixels,
        "roi_pixels": roi_pixels,
        "fr_percent": fr_percent,
        "fluorescent_outside_roi": fluorescent_outside_roi,
    }
