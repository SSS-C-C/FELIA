"""Tests de la etapa ROI (ETAPA 3).

Decisiones cubiertas:
- La ROI debe seleccionarse de forma explícita (no hay default).
- WHOLE_IMAGE es válida SOLO si se elige explícitamente.
- Una ROI vacía (0 píxeles) produce un error controlado.
"""

import numpy as np
import pytest

from app.processing.errors import InvalidRoiError, RoiRequiredError
from app.processing.stages.roi import (
    ROI_CIRCLE,
    ROI_ELLIPSE,
    ROI_WHOLE_IMAGE,
    build_roi_mask,
)


def test_roi_requires_explicit_method():
    with pytest.raises(RoiRequiredError):
        build_roi_mask(10, 10, None)


def test_roi_whole_image_requires_explicit_choice():
    # WHOLE_IMAGE es un método válido, pero pasa por el flujo normal (no es
    # un valor por defecto silencioso): debe nombrarse como método.
    mask = build_roi_mask(4, 5, ROI_WHOLE_IMAGE)
    assert mask.dtype == np.bool_
    assert mask.sum() == 20


def test_roi_circle_mask():
    mask = build_roi_mask(
        11,
        11,
        ROI_CIRCLE,
        {"cx": 5, "cy": 5, "radius": 2},
    )
    assert mask.dtype == np.bool_
    assert mask.sum() > 0
    assert mask[5, 5]  # el centro siempre pertenece a la ROI


def test_roi_circle_requires_config():
    with pytest.raises(InvalidRoiError):
        build_roi_mask(11, 11, ROI_CIRCLE, {})


def test_roi_ellipse_mask():
    mask = build_roi_mask(
        10,
        20,
        ROI_ELLIPSE,
        {"cx": 10, "cy": 5, "rx": 6, "ry": 3},
    )
    assert mask.dtype == np.bool_
    assert mask.sum() > 0


def test_roi_ellipse_requires_config():
    with pytest.raises(InvalidRoiError):
        build_roi_mask(10, 20, ROI_ELLIPSE, {"cx": 10})


def test_roi_empty_circle_raises():
    # Círculo cuyo centro queda fuera de la imagen => cero píxeles => ROI
    # inválida (regla: una ROI vacía produce un error controlado).
    with pytest.raises(InvalidRoiError):
        build_roi_mask(5, 5, ROI_CIRCLE, {"cx": -50, "cy": -50, "radius": 2})


def test_roi_unknown_method_rejected():
    with pytest.raises(InvalidRoiError):
        build_roi_mask(5, 5, "POLYGON_FREE", {})