"""Etapa COLOR: transformación de espacio de color EXPLÍCITA (ETAPA 3).

Decisión aprobada: el pipeline NO asume HSV ni ningún otro espacio por
defecto. Debe existir una selección explícita de espacio de color para esta
etapa. La conversión se ejecuta únicamente si la petición es explícita y la
conversión solicitada está soportada.

Convenios:
- ``color_space`` (destino) DEBE ser provisto de forma explícita. ``None``
  no es un valor aceptado: sin selección → excepción. No se inventa un
  espacio "por compatibilidad".
- ``source_color_space`` (origen) alerta/valida: si la conversión requiere
  conocer el origen y no se declara, se rechaza en lugar de asumir BGR/RGB
  silenciosamente. Con ``NO_TRANSFORM`` explícito y origen declarado, no se
  ejecuta ninguna conversión redundante.
- Esta etapa SOLO reordena canales (BGR<->RGB) o calcula luminancia gris
  (rec.601). NO introduce semántica de canal S/HSV/H.

Soportado en ETAPA 3:
    DESTINO := {"NO_TRANSFORM", "BGR", "RGB", "GRAY"}
    ORIGEN  := {"BGR", "RGB", "GRAY", None}  (None solo válido con NO_TRANSFORM)
"""

from __future__ import annotations

import numpy as np

from app.processing.errors import (
    ColorSpaceRequiredError,
    UnsupportedColorSpaceError,
)

__all__ = ["transform_color_space", "SUPPORTED_COLOR_SPACES"]

SUPPORTED_COLOR_SPACES = frozenset({"NO_TRANSFORM", "BGR", "RGB", "GRAY"})
_SUPPORTED_SRC = frozenset({"BGR", "RGB", "GRAY"})


def transform_color_space(
    image: np.ndarray,
    color_space: str | None,
    source_color_space: str | None = None,
) -> np.ndarray:
    """Aplica la conversión de espacio de color solicitada de forma explícita.

    Parámetros
    ----------
    image : np.ndarray
        Imagen de entrada (el pipeline NO conoce cámaras ni PIL).
    color_space : str | None
        Espacio de color DESTINO seleccionado. ``None`` → error (no se
        asume ningún espacio).
    source_color_space : str | None
        Espacio de color ORIGEN declarado. Si es ``None`` y la conversión
        pedida la requiere, se lanza error (no se asume BGR/RGB).
    """
    if color_space is None:
        raise ColorSpaceRequiredError(
            "El espacio de color debe seleccionarse de forma explícita; "
            "no se admite un default silencioso."
        )
    if color_space not in SUPPORTED_COLOR_SPACES:
        raise UnsupportedColorSpaceError(
            f"Espacio de color no soportado en ETAPA 3: {color_space!r}. "
            f"Soportados: {sorted(SUPPORTED_COLOR_SPACES)}."
        )

    if color_space == "NO_TRANSFORM":
        # Elección explícita de no transformar. No se ejecuta conversión
        # redundante. Si el origen declarado no es consistente, se valida.
        if source_color_space is not None and source_color_space not in _SUPPORTED_SRC:
            raise UnsupportedColorSpaceError(
                f"Origen declarado no soportado con NO_TRANSFORM: "
                f"{source_color_space!r}."
            )
        return image

    # Conversión real: requiere conocer el origen de forma declarada.
    if source_color_space is None:
        raise ColorSpaceRequiredError(
            "Para convertir es necesario declarar el espacio de color de "
            "origen; no se asume BGR/RGB silenciosamente."
        )
    if source_color_space not in _SUPPORTED_SRC:
        raise UnsupportedColorSpaceError(
            f"Espacio de origen no soportado: {source_color_space!r}. "
            f"Soportados: {sorted(_SUPPORTED_SRC)}."
        )

    conversion = _conversion(source_color_space, color_space)
    if conversion is None:
        raise UnsupportedColorSpaceError(
            f"Conversión no soportada en ETAPA 3: "
            f"{source_color_space!r} -> {color_space!r}."
        )
    return conversion(image)


def _conversion(src: str, dst: str) -> "object":
    """Devuelve la función de conversión para (src, dst) o ``None``."""
    key = (src, dst)
    return _CONVERSIONS.get(key)


# --- Convertidores declarados (sin asumir canal S/HSV) ----------------------

def _bgr_to_rgb(img: np.ndarray) -> np.ndarray:
    return img[..., ::-1]


def _rgb_to_bgr(img: np.ndarray) -> np.ndarray:
    return img[..., ::-1]


def _bgr_to_gray(img: np.ndarray) -> np.ndarray:
    """Luminancia rec.601 sobre canales BGR (sin canal S)."""
    return (
        np.clip(
            img[..., 0] * 0.114 + img[..., 1] * 0.587 + img[..., 2] * 0.299,
            0,
            255,
        ).astype(np.uint8)
    )


def _rgb_to_gray(img: np.ndarray) -> np.ndarray:
    """Luminancia rec.601 sobre canales RGB (sin canal S)."""
    return (
        np.clip(
            img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114,
            0,
            255,
        ).astype(np.uint8)
    )


def _gray_to_bgr(img: np.ndarray) -> np.ndarray:
    return np.repeat(img[..., np.newaxis], 3, axis=2)


def _gray_to_rgb(img: np.ndarray) -> np.ndarray:
    return np.repeat(img[..., np.newaxis], 3, axis=2)


_CONVERSIONS: dict[tuple[str, str], object] = {
    ("BGR", "RGB"): _bgr_to_rgb,
    ("RGB", "BGR"): _rgb_to_bgr,
    ("BGR", "GRAY"): _bgr_to_gray,
    ("RGB", "GRAY"): _rgb_to_gray,
    ("GRAY", "BGR"): _gray_to_bgr,
    ("GRAY", "RGB"): _gray_to_rgb,
}
