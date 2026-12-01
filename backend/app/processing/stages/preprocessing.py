"""Etapa PREPROCESSING: preprocesamiento EXPLÍCITO (ETAPA 3).

Decisión aprobada:
- Debe existir una etapa de preprocesamiento configurable.
- La opción por defecto y explícitamente declarada es ``NO_OP`` (no se
  aplica ninguna operación). Esta es la ÚNICA operación implementada en
  ETAPA 3: NO se inventan blur, kernel, normalización, ecualización, etc.

Convenios:
- ``preprocessing`` acepta ``None`` o el string ``"NO_OP"`` para "no
  preprocesar" de forma explícita.
- Cualquier otra operación solicitada → UnsupportedPreprocessingError.
  Nunca se aplica una operación no solicitada.
"""

from __future__ import annotations

import numpy as np

from app.processing.errors import UnsupportedPreprocessingError

__all__ = ["apply_preprocessing", "NO_OP"]

NO_OP = "NO_OP"
_SUPPORTED = frozenset({NO_OP})


def apply_preprocessing(image: np.ndarray, preprocessing: object = None) -> np.ndarray:
    """Aplica la etapa de preprocesamiento configurada.

    Parámetros
    ----------
    image : np.ndarray
        Imagen de entrada.
    preprocessing : object, opcional
        ``None`` o ``"NO_OP"``: no se preprocesa (explícito). El pipeline lo
        toma de ``processing_configuration.preprocessing``.

    Devuelve la imagen sin cambios (ETAPA 3 solo soporta NO_OP).

    Lanza
    -----
    - UnsupportedPreprocessingError si se solicita cualquier otra operación.
    """
    if preprocessing is None:
        return image
    if isinstance(preprocessing, str) and preprocessing in _SUPPORTED:
        return image
    raise UnsupportedPreprocessingError(
        f"Preprocesamiento no soportado en ETAPA 3: {preprocessing!r}. "
        f"Únicamente soportado: {sorted(_SUPPORTED)} (no se inventan "
        "blur/kernel/normalización)."
    )