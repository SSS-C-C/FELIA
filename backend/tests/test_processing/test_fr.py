"""Tests de la función pura compute_fr (ETAPA 3).

NOTA: estos casos (0%, 25%, 100%) son únicamente pruebas matemáticas de
software. NO representan validación experimental, exactitud clínica ni
rendimiento de ningún método.
"""

import pytest

from app.processing.errors import InvalidRoiForMeasurementError
from app.processing.errors import MeasurementValidationError
from app.processing.fr import compute_fr


def test_fr_0_percent():
    assert compute_fr(0, 100) == 0.0


def test_fr_25_percent():
    assert compute_fr(25, 100) == 25.0


def test_fr_100_percent():
    assert compute_fr(200, 200) == 100.0


def test_fr_float_precision():
    assert compute_fr(1, 4) == 25.0
    assert compute_fr(3, 4) == 75.0


def test_fr_rejects_roi_zero():
    with pytest.raises(InvalidRoiForMeasurementError):
        compute_fr(0, 0)


def test_fr_rejects_negative_fluorescent():
    with pytest.raises(MeasurementValidationError):
        compute_fr(-1, 100)


def test_fr_rejects_fluorescent_greater_than_roi():
    with pytest.raises(MeasurementValidationError):
        compute_fr(150, 100)


def test_fr_is_deterministic_for_counts():
    assert compute_fr(7, 100) == compute_fr(7, 100)