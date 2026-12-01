"""Etapa CHANNEL: selección de canal EXPLÍCITA (ETAPA 3).

Decisión aprobada:
- NO se asume el canal S (saturación) ni ningún otro por defecto.
- El pipeline nunca "elige un canal silenciosamente" para que la siguiente
  etapa funcione: si OTSU (que opera sobre una sola matriz 2D) recibe una
  imagen multicanal, ES OBLIGATORIO declarar qué canal usar EXPLÍCITAMENTE.

Convenios:
- ``channel`` puede ser:
    * ``None``  → solo válido si la imagen ya es 2D (GRAY): no hay selección
                  porque no hay canales que elegir. Nunca se usa para "deducir".
    * int       → índice de canal (0..C-1) seleccionado de forma explícita.
- Si la imagen es multicanal y ``channel`` es ``None`` → ChannelRequiredError.
- Si ``channel`` es int y la imagen es 2D (GRAY) → error (canal inexistente).
"""

from __future__ import annotations

import numpy as np

from app.processing.errors import (
    ChannelRequiredError,
    UnsupportedChannelError,
)

__all__ = ["select_channel"]


def select_channel(image: np.ndarray, channel: int | None) -> np.ndarray:
    """Devuelve un arreglo 2D con el canal explícitamente seleccionado.

    Parámetros
    ----------
    image : np.ndarray (2D o 3D)
        Imagen. 3D => (H, W, C). 2D => (H, W) ya es monocanal.
    channel : int | None
        Índice de canal (0..C-1) seleccionado de forma explícita.

    Devuelve
    --------
    np.ndarray 2D (H, W) del canal seleccionado.

    Lanza
    -----
    - UnsupportedChannelError si la imagen no es 2D ni 3D.
    - ChannelRequiredError si la imagen es multicanal y no se declaró canal.
    - UnsupportedChannelError si el índice de canal está fuera de rango.
    """
    if image.ndim not in (2, 3):
        raise UnsupportedChannelError(
            "La selección de canal solo opera sobre imágenes 2D o 3D; "
            f"se recibió un array {image.ndim}D."
        )

    if image.ndim == 2:
        if channel is not None:
            raise UnsupportedChannelError(
                "La imagen es monocanal (2D); no hay canales que seleccionar "
                f"pero se recibió channel={channel!r}."
            )
        return image

    n_channels = image.shape[2]
    if channel is None:
        raise ChannelRequiredError(
            "La imagen es multicanal y la etapa requiere una sola matriz; "
            "debe declararse explícitamente qué canal usar (NO se elige "
            "silenciosamente un canal). `channel` no puede ser None aquí."
        )
    if not isinstance(channel, int):
        raise UnsupportedChannelError(
            f"channel debe ser un índice entero; se recibió {channel!r}."
        )
    if channel < 0 or channel >= n_channels:
        raise UnsupportedChannelError(
            f"Canal fuera de rango: channel={channel}, imagen con "
            f"{n_channels} canal(es)."
        )
    return image[..., channel]