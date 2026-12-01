"""Tests de la etapa SEGMENTATION (ETAPA 3).

Decisiones cubiertas:
- No hay método de segmentación por defecto (debe ser explícito).
- OTSU (candidato) produce un threshold_used NUMÉRICO.
- MASK_INPUT produce threshold_used = None (no hay umbral).
- MASK_INPUT requiere una máscara de entrada explícita.
- FIXED_THRESHOLD NO está soportado en esta etapa.
"""

import numpy as np
import pytest

from app.processing.errors import (
    MissingMaskInputError,
    SegmentationRequiredError,
    UnsupportedSegmentationMethodError,
)
from app.processing.stages.segmentation import (
    SEGMENTATION_MASK_INPUT,
    SEGMENTATION_OTSU,
    segment,
)


def test_segmentation_requires_explicit_method():
    image = np.zeros((8, 8), dtype=np.uint8)
    with pytest.raises(SegmentationRequiredError):
        segment(image, None)


def test_segmentation_requires_supported_method():
    image = np.zeros((8, 8), dtype=np.uint8)
    with pytest.raises(UnsupportedSegmentationMethodError):
        segment(image, "FIXED_THRESHOLD")


def test_segmentation_otsu_returns_numeric_threshold():
    gray = np.zeros((8, 8), dtype=np.uint8)
    gray[:, 4:] = 200  # mitad brillante, mitad oscuro => Otsu bimodal
    mask, threshold = segment(gray, SEGMENTATION_OTSU)
    assert mask.dtype == np.bool_
    assert threshold is not None
    assert isinstance(threshold, float)
    assert 0.0 <= threshold <= 255.0


def test_segmentation_otsu_mask_is_boolean():
    gray = np.zeros((8, 8), dtype=np.uint8)
    gray[:, 4:] = 200
    mask, _ = segment(gray, SEGMENTATION_OTSU)
    assert set(np.unique(mask)).issubset({True, False})
    assert mask.sum() == 32  # la mitad brillante se clasifica fluorescente


def test_segmentation_mask_input_returns_none_threshold():
    image = np.zeros((8, 8), dtype=np.uint8)
    classification = np.zeros((8, 8), dtype=np.uint8)
    classification[:, :4] = 1  # la mitad izquierda es fluorescencia
    mask, threshold = segment(
        image, SEGMENTATION_MASK_INPUT, classification_mask=classification
    )
    assert threshold is None
    assert mask.dtype == np.bool_
    assert mask.sum() == 32


def test_segmentation_mask_input_requires_explicit_mask():
    image = np.zeros((8, 8), dtype=np.uint8)
    with pytest.raises(MissingMaskInputError):
        segment(image, SEGMENTATION_MASK_INPUT, None)


def test_segmentation_mask_input_respects_provided_boolean():
    image = np.zeros((8, 8), dtype=np.uint8)
    classification = np.zeros((8, 8), dtype=bool)
    classification[0, 0] = True
    mask, threshold = segment(
        image, SEGMENTATION_MASK_INPUT, classification_mask=classification
    )
    assert threshold is None
    assert mask.sum() == 1
    assert mask[0, 0]