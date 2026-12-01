"""Tests de las etapas COLOR y CHANNEL (ETAPA 3).

Decisiones cubiertas:
- NO se asume HSV ni canal S: el espacio de color destino debe declararse
  explícitamente y solo se ejecuta la conversión solicitada.
- La selección de canal es explícita; nunca se elige un canal silenciosamente.
"""

import numpy as np
import pytest

from app.processing.errors import (
    ChannelRequiredError,
    ColorSpaceRequiredError,
    UnsupportedChannelError,
    UnsupportedColorSpaceError,
)
from app.processing.stages.channel import select_channel
from app.processing.stages.color import transform_color_space


def test_color_requires_explicit_space():
    image = np.zeros((4, 4, 3), dtype=np.uint8)
    with pytest.raises(ColorSpaceRequiredError):
        transform_color_space(image, None)


def test_color_no_transform_is_explicit_choice():
    image = np.zeros((4, 4), dtype=np.uint8)
    out = transform_color_space(image, "NO_TRANSFORM")
    np.testing.assert_array_equal(out, image)


def test_color_rejects_unsupported_space():
    image = np.zeros((4, 4, 3), dtype=np.uint8)
    with pytest.raises(UnsupportedColorSpaceError):
        transform_color_space(image, "HSV", source_color_space="BGR")


def test_color_bgr_to_rgb_requires_source():
    image = np.zeros((4, 4, 3), dtype=np.uint8)
    with pytest.raises(ColorSpaceRequiredError):
        transform_color_space(image, "RGB")  # sin origen declarado


def test_color_bgr_to_rgb_changes_channel_order():
    image = np.zeros((2, 2, 3), dtype=np.uint8)
    image[..., 2] = 200  # canal R (BGR) = 200
    out = transform_color_space(image, "RGB", source_color_space="BGR")
    # En RGB el valor 200 queda en el canal 0 (R).
    assert out[..., 0].max() == 200
    assert out[..., 2].max() == 0


def test_channel_mono_requires_declared_int():
    # Imagen 2D: no hay canales que elegir; si se declara un channel con
    # valor distinto, es un error (no se deduce silenciosamente).
    mono = np.zeros((4, 4), dtype=np.uint8)
    out = select_channel(mono, None)
    np.testing.assert_array_equal(out, mono)
    with pytest.raises(UnsupportedChannelError):
        select_channel(mono, 0)


def test_channel_multichannel_requires_explicit_selection():
    image = np.zeros((4, 4, 3), dtype=np.uint8)
    with pytest.raises(ChannelRequiredError):
        select_channel(image, None)


def test_channel_out_of_range_rejected():
    image = np.zeros((4, 4, 3), dtype=np.uint8)
    with pytest.raises(UnsupportedChannelError):
        select_channel(image, 5)


def test_channel_selects_declared_index():
    image = np.zeros((2, 2, 3), dtype=np.uint8)
    image[..., 1] = 42
    out = select_channel(image, 1)
    np.testing.assert_array_equal(out, np.full((2, 2), 42, dtype=np.uint8))