"""Etapa SEGMENTATION: separación fluorescencia/fondo (ETAPA 3).

Decisiones aprobadas:
- NO existe un método de segmentación por defecto: debe seleccionarse
  explícitamente en la configuración.
- Métodos soportados en esta etapa: ``OTSU`` (implementado como método
  CANDIDATO; NO está validado experimentalmente) y ``MASK_INPUT`` (entrada
  de máscara ya provista; permite desacoplar la medición de la calidad del
  segmentador y alimentar tests sintéticos).
- NO se implementa ``FIXED_THRESHOLD`` en esta etapa.
- ``threshold_used``:
    * OTSU        → valor numérico de umbral que OTSU calculó.
    * MASK_INPUT  → ``None`` (no hay umbral; la máscara se entregó).

Convenios de salida:
- La segmentación entrega un ndarray BOOLEANO (True = fluorescente). La
  medición NUNCA depende de si el foreground es 1 o 255.
- MASK_INPUT recibe el mapa de clases y lo convierte a booleano de forma
  explícita (`True` = fluorescente) o lo usa tal cual si ya es bool.
"""

from __future__ import annotations

import numpy as np

from app.processing.errors import (
    MissingMaskInputError,
    SegmentationRequiredError,
    UnsupportedSegmentationMethodError,
)

__all__ = [
    "SEGMENTATION_OTSU",
    "SEGMENTATION_MASK_INPUT",
    "SUPPORTED_SEGMENTATION_METHODS",
    "segment",
]

SEGMENTATION_OTSU = "OTSU"
SEGMENTATION_MASK_INPUT = "MASK_INPUT"
SUPPORTED_SEGMENTATION_METHODS = frozenset(
    {SEGMENTATION_OTSU, SEGMENTATION_MASK_INPUT}
)

# Nota: FIXED_THRESHOLD NO está soportado en ETAPA 3 (decisión aprobada).


def segment(
    image_2d: np.ndarray,
    segmentation_method: str | None,
    classification_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, float | None]:
    """Segmenta una matriz 2D y devuelve (mask_bool, threshold_used).

    Parámetros
    ----------
    image_2d : np.ndarray (2D, dtype numérico)
        Matriz monocanal (el pipeline ya seleccionó canal/color).
    segmentation_method : str | None
        Método explícitamente seleccionado: ``OTSU`` o ``MASK_INPUT``.
    classification_mask : np.ndarray | None
        Para ``MASK_INPUT``: máscara de entrada (bool o 0/1) con la misma
        forma que ``image_2d``. Obligatoria para ese método.

    Devuelve
    --------
    (mask_bool, threshold_used)
        mask_bool : np.ndarray dtype bool (True = fluorescente)
        threshold_used : float | None (numérico para OTSU; None para MASK_INPUT)

    Lanza
    -----
    - SegmentationRequiredError si no se seleccionó método (o no se reconoce).
    - UnsupportedSegmentationMethodError si el método no está en ETAPA 3
      (p. ej. FIXED_THRESHOLD).
    - MissingMaskInputError si MASK_INPUT no recibe la máscara de entrada.
    """
    if segmentation_method is None:
        raise SegmentationRequiredError(
            "El método de segmentación debe seleccionarse de forma explícita; "
            "no existe un método por defecto."
        )
    if segmentation_method not in SUPPORTED_SEGMENTATION_METHODS:
        raise UnsupportedSegmentationMethodError(
            f"Método de segmentación no soportado en ETAPA 3: "
            f"{segmentation_method!r}. Soportados: "
            f"{sorted(SUPPORTED_SEGMENTATION_METHODS)}. "
            "(FIXED_THRESHOLD no está implementado en esta etapa)."
        )

    if segmentation_method == SEGMENTATION_OTSU:
        return _otsu(image_2d)

    # MASK_INPUT
    if classification_mask is None:
        raise MissingMaskInputError(
            "El método MASK_INPUT requiere una máscara de entrada explícita; "
            "no se calculó ninguna (no se inventa una máscara)."
        )
    mask = _as_boolean_mask(classification_mask)
    if mask.shape != image_2d.shape:
        raise MissingMaskInputError(
            "La máscara de entrada no coincide con la imagen: "
            f"{mask.shape} vs {image_2d.shape}."
        )
    return mask, None


def _otsu(mono: np.ndarray) -> tuple[np.ndarray, float]:
    """OTSU: umbral automático de Otsu (CANDIDATO; no validado).

    Devuelve (mask_bool, threshold_used). ``threshold_used`` es el valor
    que OTSU determinó automáticamente (nunca un "umbral sanitario").
    """
    gray = _as_uint8(mono)
    # threshold_otsu es el umbral calculado por Otsu.
    threshold_otsu, binary = _cv2_otsu(gray)
    return binary > 0, float(threshold_otsu)


def _cv2_otsu(gray: np.ndarray) -> tuple[float, np.ndarray]:
    """Envuelve la llamada a OpenCV: Otsu (`THRESH_BINARY | THRESH_OTSU`)."""
    import cv2  # import tardío: la etapa depende de OpenCV al ejecutarse.

    thr, binary = cv2.threshold(
        gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    return thr, binary


def _as_uint8(mono: np.ndarray) -> np.ndarray:
    """Convierte una matriz 2D numérica a uint8 para OTSU (sin inventar)."""
    if mono.ndim != 2:
        raise UnsupportedSegmentationMethodError(
            "OTSU requiere una matriz monocanal 2D; se recibió un array "
            f"{mono.ndim}D. El canal debe seleccionarse antes."
        )
    if mono.dtype != np.uint8:
        return np.clip(mono, 0, 255).astype(np.uint8)
    return mono


def _as_boolean_mask(values: np.ndarray) -> np.ndarray:
    """Convierte la máscara de entrada a booleano (True = fluorescente)."""
    if not isinstance(values, np.ndarray):
        raise MissingMaskInputError(
            "MASK_INPUT espera un ndarray como máscara de entrada."
        )
    if values.dtype == np.bool_:
        return values
    if values.dtype in (np.uint8, np.int_, np.int64, np.int32, np.float64):
        return values != 0
    raise MissingMaskInputError(
        f"MASK_INPUT no sabe interpretar la máscara de dtype {values.dtype}; "
        "provéela como bool o 0/1 numérico."
    )