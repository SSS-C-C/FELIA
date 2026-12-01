"""Etapa MORPHOLOGY: operaciones morfológicas OPCIONALES (ETAPA 3).

Decisión aprobada:
- La morfología es opcional/configurable y DEBE poder expresarse en estado
  "desactivada": ``NONE`` / ``OFF`` por defecto.
- Ninguna operación morfológica se ejecuta si no está explícitamente
  configurada. No se inventan kernel, tamaño, iteraciones ni operación.
- En ETAPA 3 el pipeline SÍ admite aplicar morfología si el usuario la
  configura explícitamente (kernel declarado, operación declarada, número
  de iteraciones declarado). Si se pide morfología sin configuración
  suficiente → error controlado (no se inventan valores).

Estado de configuración aceptado:
    ``morphology = None``                          → NONE (desactivada).
    ``morphology = {"op": "NONE"}``                → NONE (explícita).
    ``morphology = {"op": "ERODE"|"DILATE",
                     "kernel_size": int>=1,
                     "iterations": int>=1}``       → se aplica la operación.
"""

from __future__ import annotations

import numpy as np

from app.processing.errors import (
    MorphologyNotConfiguredError,
    UnsupportedMorphologyOperationError,
)

__all__ = ["morphology_none", "SUPPORTED_MORPHOLOGY_OPS", "apply_morphology"]

SUPPORTED_MORPHOLOGY_OPS = frozenset({"ERODE", "DILATE"})
_NONE_MARKERS = frozenset({"NONE", "OFF", None})

MORPHOLOGY_NONE = "NONE"


def apply_morphology(
    mask: np.ndarray,
    morphology: object | None = None,
) -> np.ndarray:
    """Aplica morfología SOLO si fue configurada explícitamente.

    Parámetros
    ----------
    mask : np.ndarray (bool)
        Máscara booleana (True = fluorescente).
    morphology : object | None
        Configuración de morfología (ver docstring del módulo).

    Devuelve la máscara (igual si NO se aplicó morfología).

    Lanza
    -----
    - MorphologyNotConfiguredError si se pide una operación sin el detalle
      requerido (kernel_size/iterations). No se inventan valores.
    - UnsupportedMorphologyOperationError para operaciones no soportadas.
    """
    if morphology is None:
        return mask
    if isinstance(morphology, dict):
        op = morphology.get("op", "NONE")
        if op in _NONE_MARKERS:
            return mask
        if op not in SUPPORTED_MORPHOLOGY_OPS:
            raise UnsupportedMorphologyOperationError(
                f"Operación morfológica no soportada en ETAPA 3: {op!r}. "
                f"Soportadas: {sorted(SUPPORTED_MORPHOLOGY_OPS)}. "
                "Ninguna morfología se aplica silenciosamente."
            )
        kernel_size = morphology.get("kernel_size")
        iterations = morphology.get("iterations")
        if not isinstance(kernel_size, int) or kernel_size < 1:
            raise MorphologyNotConfiguredError(
                "Morfología requiere kernel_size entero >= 1 declarado; "
                "no se inventa un kernel."
            )
        if not isinstance(iterations, int) or iterations < 1:
            raise MorphologyNotConfiguredError(
                "Morfología requiere iterations entero >= 1 declarado; "
                "no se inventan iteraciones."
            )
        return _apply_with_cv2(mask, op, kernel_size, iterations)

    raise MorphologyNotConfiguredError(
        "Configuración de morfología no reconocida; se esperaba dict o None. "
        "Ninguna morfología se aplica silenciosamente."
    )


def _apply_with_cv2(mask: np.ndarray, op: str, ksize: int, iters: int) -> np.ndarray:
    """Aplica la operación morfológica declarada (con kernel declarado)."""
    import cv2  # OpenCV se necesita solo cuando hay morfología activa.

    kernel = np.ones((ksize, ksize), np.uint8)
    if op == "ERODE":
        out = cv2.erode(mask.astype(np.uint8), kernel, iterations=iters)
    else:  # DILATE
        out = cv2.dilate(mask.astype(np.uint8), kernel, iterations=iters)
    return out > 0