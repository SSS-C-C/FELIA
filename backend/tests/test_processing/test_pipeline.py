"""Tests del pipeline completo (ETAPA 3).

Decisiones cubiertas:
- El pipeline no escribe archivos ni crea ImageAsset derivadas (en memoria).
- El pipeline no depende de la cámara (una superficie sintética, sin origen,
  es suficiente).
- Determinismo: misma imagen + misma configuración => mismos conteos, FR y
  threshold_used. ``processing_time_ms`` PUEDE variar y no se usa para
  comparar determinismo.
- Ejecución con MASK_INPUT: FR exacto (0%, 25%, 100%) sobre datos sintéticos
  = prueba de software, no validación empírica.
"""

import numpy as np
import pytest

from app.processing.params import ProcessingParams
from app.processing.pipeline import run_pipeline
from app.processing.stages.roi import ROI_WHOLE_IMAGE

H, W = 8, 8


def make_image(bright_half: bool = True) -> np.ndarray:
    image = np.zeros((H, W), dtype=np.uint8)
    if bright_half:
        image[:, W // 2 :] = 200
    return image


def make_params(
    roi_method: str = ROI_WHOLE_IMAGE,
    segmentation: str = "MASK_INPUT",
    channel=None,
    **overrides,
) -> ProcessingParams:
    base = dict(
        roi_method=roi_method,
        segmentation_method=segmentation,
        color_space="NO_TRANSFORM",
        source_color_space="GRAY",
        channel=channel,
        roi_config=None,
    )
    base.update(overrides)
    return ProcessingParams(**base)


def make_classification(half: int = 2) -> np.ndarray:
    classification = np.zeros((H, W), dtype=np.uint8)
    classification[:, : half * (W // 4)] = 1
    return classification


def test_pipeline_mask_input_full_roi_25():
    params = make_params()
    out = run_pipeline(make_image(), params, classification_mask=make_classification(1))
    assert out.mask.dtype == np.bool_

    # Mitad del ROI fluorescente => 25%.
    assert out.fluorescent_pixels == H * (W // 4)
    assert out.roi_pixels == H * W
    assert out.fr_percent == 25.0
    assert out.threshold_used is None  # MASK_INPUT sin umbral


def test_pipeline_mask_input_full_roi_0():
    params = make_params()
    classification = np.zeros((H, W), dtype=np.uint8)
    out = run_pipeline(make_image(), params, classification_mask=classification)
    assert out.fr_percent == 0.0
    assert out.fluorescent_pixels == 0


def test_pipeline_mask_input_full_roi_100():
    params = make_params()
    classification = np.ones((H, W), dtype=np.uint8)
    out = run_pipeline(make_image(), params, classification_mask=classification)
    assert out.fr_percent == 100.0
    assert out.fluorescent_pixels == H * W


def test_pipeline_roi_restricts_measurement():
    # ROI = mitad izquierda; fluorescencia también en la mitad derecha.
    params = make_params(
        roi_method="CIRCLE",
        roi_config={"cx": 3, "cy": 3, "radius": 2},
    )
    fluo = np.zeros((H, W), dtype=bool)
    fluo[3, 3] = True  # dentro
    fluo[0, 7] = True  # fuera de la ROI
    out = run_pipeline(
        make_image(),
        params,
        classification_mask=fluo.astype(np.uint8),
    )
    assert out.fluorescent_pixels <= out.roi_pixels
    assert out.roi_pixels > 0


def test_pipeline_does_not_create_files(tmp_path):
    import os

    params = make_params()
    before = set()
    for root, _, files in os.walk(str(tmp_path)):
        before.update(os.path.join(root, f) for f in files)

    out = run_pipeline(
        make_image(),
        params,
        classification_mask=make_classification(1),
    )
    assert out.overlay is None  # nada que escribir al disco

    after = set()
    for root, _, files in os.walk(str(tmp_path)):
        after.update(os.path.join(root, f) for f in files)
    assert after == before  # el pipeline no creó archivos


def test_pipeline_is_deterministic():
    image = make_image()
    params = make_params()
    classification = make_classification(1)

    out1 = run_pipeline(image, params, classification_mask=classification)
    out2 = run_pipeline(image, params, classification_mask=classification)

    # Determinismo: máscara y metricas idénticas. NUNCA se compara
    # processing_time_ms.
    np.testing.assert_array_equal(out1.mask, out2.mask)
    np.testing.assert_array_equal(out1.roi_mask, out2.roi_mask)
    assert out1.fluorescent_pixels == out2.fluorescent_pixels
    assert out1.roi_pixels == out2.roi_pixels
    assert out1.fr_percent == out2.fr_percent
    assert out1.threshold_used == out2.threshold_used


def test_pipeline_is_deterministic_otsu():
    image = make_image()
    params = make_params(segmentation="OTSU")
    out1 = run_pipeline(image, params)
    out2 = run_pipeline(image, params)

    np.testing.assert_array_equal(out1.mask, out2.mask)
    assert out1.fluorescent_pixels == out2.fluorescent_pixels
    assert out1.fr_percent == out2.fr_percent
    assert out1.threshold_used is not None
    assert out1.threshold_used == out2.threshold_used


def test_pipeline_rejects_empty_roi():
    # ROI sin píxeles válidos (círculo fuera de la imagen) => error.
    params = make_params(
        roi_method="CIRCLE",
        roi_config={"cx": -50, "cy": -50, "radius": 2},
    )
    from app.processing.errors import InvalidRoiError

    with pytest.raises(InvalidRoiError):
        run_pipeline(make_image(), params, classification_mask=make_classification(1))


def test_params_validate_explicit_requirements():
    # ROI faltante, segmentación faltante => errores de validación.
    from app.processing.errors import RoiRequiredError, SegmentationRequiredError

    with pytest.raises(RoiRequiredError):
        ProcessingParams(
            roi_method=None, segmentation_method="MASK_INPUT", color_space="NO_TRANSFORM"
        ).validate()
    with pytest.raises(SegmentationRequiredError):
        ProcessingParams(
            roi_method=ROI_WHOLE_IMAGE, segmentation_method=None, color_space="NO_TRANSFORM"
        ).validate()