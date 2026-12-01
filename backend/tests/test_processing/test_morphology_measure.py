"""Tests de la etapa MORPHOLOGY y de la MEDICIÓN (ETAPA 3).

Decisiones cubiertas:
- Morfología NONE por defecto: no se modifica la máscara.
- Ninguna operación morfológica se ejecuta si no está explícitamente
  configurada (no se inventan kernel/iteraciones).
- La medición cuenta SOLO píxeles dentro de la ROI.
- La máscara es booleana (True = fluorescente); el FR se calcula sobre
  conteos, nunca sobre intensidades (por eso measure + compute_fr).
"""

import numpy as np
import pytest

from app.processing.errors import (
    InvalidRoiForMeasurementError,
    MorphologyNotConfiguredError,
    UnsupportedMorphologyOperationError,
)
from app.processing.stages.measure import measure_fluorescent
from app.processing.stages.morphology import MORPHOLOGY_NONE, apply_morphology


def test_morphology_none_does_not_modify_mask():
    mask = np.zeros((4, 4), dtype=bool)
    mask[1, 1] = True
    out = apply_morphology(mask, None)
    np.testing.assert_array_equal(out, mask)


def test_morphology_explicit_none_marker_identity():
    mask = np.zeros((4, 4), dtype=bool)
    out = apply_morphology(mask, {"op": MORPHOLOGY_NONE})
    np.testing.assert_array_equal(out, mask)


def test_morphology_requires_explicit_kernel():
    mask = np.zeros((4, 4), dtype=bool)
    with pytest.raises(MorphologyNotConfiguredError):
        apply_morphology(mask, {"op": "ERODE"})


def test_morphology_rejects_unknown_operation():
    mask = np.zeros((4, 4), dtype=bool)
    with pytest.raises(UnsupportedMorphologyOperationError):
        apply_morphology(
            mask, {"op": "TOPHAT", "kernel_size": 3, "iterations": 1}
        )


def test_morphology_with_explicit_config_alters_mask():
    # DILATE con kernel 3x3 declarado: expande el píxel True (explícito).
    mask = np.zeros((5, 5), dtype=bool)
    mask[2, 2] = True
    out = apply_morphology(
        mask, {"op": "DILATE", "kernel_size": 3, "iterations": 1}
    )
    assert out.sum() > mask.sum()
    assert mask.shape == out.shape


def test_measure_rejects_non_boolean_masks():
    roi = np.ones((4, 4), dtype=bool)
    fluo = np.ones((4, 4), dtype=np.uint8)  # int8 no es bool
    with pytest.raises(InvalidRoiForMeasurementError):
        measure_fluorescent(fluo, roi)


def test_measure_requires_matching_shapes():
    roi = np.ones((4, 4), dtype=bool)
    fluo = np.ones((4, 8), dtype=bool)
    with pytest.raises(InvalidRoiForMeasurementError):
        measure_fluorescent(fluo, roi)


def test_measure_counts_only_inside_roi():
    roi = np.zeros((4, 4), dtype=bool)
    roi[:, :2] = True  # la ROI es la mitad izquierda (8 píxeles)

    fluo = np.zeros((4, 4), dtype=bool)
    fluo[0, 0] = True  # dentro de la ROI
    fluo[0, 3] = True  # FUERA de la ROI (no debe contarse)

    result = measure_fluorescent(fluo, roi)
    assert result["fluorescent_pixels"] == 1
    assert result["roi_pixels"] == 8
    assert result["fr_percent"] == 12.5  # (1/8)*100
    assert result["fluorescent_outside_roi"] == 1


def test_measure_full_inside_roi_is_100_percent():
    roi = np.ones((6, 6), dtype=bool)
    fluo = np.ones((6, 6), dtype=bool)
    result = measure_fluorescent(fluo, roi)
    assert result["fluorescent_pixels"] == 36
    assert result["roi_pixels"] == 36
    assert result["fr_percent"] == 100.0


def test_measure_empty_roi_rejected():
    roi = np.zeros((4, 4), dtype=bool)
    fluo = np.zeros((4, 4), dtype=bool)
    with pytest.raises(InvalidRoiForMeasurementError):
        measure_fluorescent(fluo, roi)