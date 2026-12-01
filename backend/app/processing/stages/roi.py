"""Etapa ROI: selección explícita de región de interés (ETAPA 3).

Decisiones aprobadas:
- NO existe una ROI por defecto: el usuario debe seleccionarla de forma
  explícita. ``roi_method`` debe ser provisto y reconocido.
- ``WHOLE_IMAGE`` es una ROI válida pero SOLO si se selecciona explícitamente
  (es el método más simple; no se deduce silenciosamente).
- ``CIRCLE`` y ``ELLIPSE`` se pueden implementar como primitivas geométricas
  de construcción de la región (NO constituyen experiencia o validación
  científica: son solo geometría para delimitar la ROI).
- Cualquier región vacía (roi_pixels == 0) → error controlado.

Métodos soportados en ETAPA 3:
    {"WHOLE_IMAGE", "CIRCLE", "ELLIPSE"}
"""

from __future__ import annotations

import numpy as np

from app.processing.errors import InvalidRoiError, RoiRequiredError

__all__ = [
    "ROI_WHOLE_IMAGE",
    "ROI_CIRCLE",
    "ROI_ELLIPSE",
    "ROI_RECTANGLE",
    "SUPPORTED_ROI_METHODS",
    "build_roi_mask",
]

ROI_WHOLE_IMAGE = "WHOLE_IMAGE"
ROI_CIRCLE = "CIRCLE"
ROI_ELLIPSE = "ELLIPSE"
ROI_RECTANGLE = "RECTANGLE"
SUPPORTED_ROI_METHODS = frozenset({ROI_WHOLE_IMAGE, ROI_CIRCLE, ROI_ELLIPSE, ROI_RECTANGLE})


def build_roi_mask(
    height: int,
    width: int,
    roi_method: str | None,
    roi_config: dict | None = None,
) -> np.ndarray:
    """Construye la máscara booleana de la ROI (True = pertenece a la ROI).

    Parámetros
    ----------
    height : int
        Altura de la imagen (filas).
    width : int
        Ancho de la imagen (columnas).
    roi_method : str | None
        Método de ROI, seleccionado de forma explícita (obligatorio).
    roi_config : dict | None
        Parámetros de la ROI para geometrías (CIRCLE/ELLIPSE).

    Devuelve
    --------
    np.ndarray (height, width) dtype=bool; True = píxel dentro de la ROI.

    Lanza
    -----
    - RoiRequiredError si ``roi_method`` no fue provisto.
    - InvalidRoiError si el método no está soportado o la ROI queda vacía.
    """
    if roi_method is None:
        raise RoiRequiredError(
            "La ROI debe seleccionarse de forma explícita; no existe ROI "
            "por defecto (sí se admite WHOLE_IMAGE, pero debe elegirse)."
        )
    if roi_method not in SUPPORTED_ROI_METHODS:
        raise InvalidRoiError(
            f"Método de ROI no soportado en ETAPA 3: {roi_method!r}. "
            f"Soportados: {sorted(SUPPORTED_ROI_METHODS)}."
        )

    if roi_method == ROI_WHOLE_IMAGE:
        mask = np.ones((height, width), dtype=bool)
    elif roi_method == ROI_CIRCLE:
        mask = _circle_mask(height, width, roi_config)
    elif roi_method == ROI_RECTANGLE:
        mask = _rectangle_mask(height, width, roi_config)
    else:  # ROI_ELLIPSE
        mask = _ellipse_mask(height, width, roi_config)

    if int(mask.sum()) == 0:
        raise InvalidRoiError(
            "La ROI configurada no contiene ningún píxel válido (vacía)."
        )
    return mask


def _circle_mask(height: int, width: int, roi_config: dict | None) -> np.ndarray:
    """Máscara CIRCLE (primitiva geométrica; sin valor experimental).

    roi_config (explícitos):
        - "cx": columna del centro (int)
        - "cy": fila del centro (int)
        - "radius": radio en píxeles (int)
    Si faltan o son no-numéricos → InvalidRoiError.
    """
    config = roi_config or {}
    cy = config.get("cy")
    cx = config.get("cx")
    radius = config.get("radius")
    if not all(isinstance(v, (int, float)) for v in (cy, cx, radius)):
        raise InvalidRoiError(
            "CIRCLE requiere 'cy', 'cx' y 'radius' numéricos en roi_config."
        )
    yy, xx = np.mgrid[0:height, 0:width]
    dist2 = (yy - cy) ** 2 + (xx - cx) ** 2
    return dist2 <= radius * radius


def _ellipse_mask(height: int, width: int, roi_config: dict | None) -> np.ndarray:
    """Máscara ELLIPSE (primitiva geométrica; sin valor experimental).

    roi_config (explícitos):
        - "cx": columna del centro (int)
        - "cy": fila del centro (int)
        - "rx": semieje horizontal (int)
        - "ry": semieje vertical (int)
    """
    config = roi_config or {}
    cy = config.get("cy")
    cx = config.get("cx")
    rx = config.get("rx")
    ry = config.get("ry")
    if not all(
        isinstance(v, (int, float)) for v in (cy, cx, rx, ry)
    ) or rx <= 0 or ry <= 0:
        raise InvalidRoiError(
            "ELLIPSE requiere 'cy', 'cx', 'rx' y 'ry' numéricos con rx,ry>0."
        )
    yy, xx = np.mgrid[0:height, 0:width]
    norm = ((yy - cy) / ry) ** 2 + ((xx - cx) / rx) ** 2
    return norm <= 1.0

def _rectangle_mask(height: int, width: int, roi_config: dict | None) -> np.ndarray:
    """ROI rectangular explícita, coordenadas de píxeles [x,y,w,h]."""
    cfg = roi_config or {}
    vals = [cfg.get(k) for k in ("x", "y", "w", "h")]
    if not all(isinstance(v, (int, float)) and np.isfinite(v) for v in vals):
        raise InvalidRoiError("RECTANGLE requiere x, y, w, h numéricos")
    x, y, w, h = (int(v) for v in vals)
    if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > width or y + h > height:
        raise InvalidRoiError("RECTANGLE debe estar dentro de la imagen y tener área positiva")
    mask = np.zeros((height, width), dtype=bool)
    mask[y:y+h, x:x+w] = True
    return mask
