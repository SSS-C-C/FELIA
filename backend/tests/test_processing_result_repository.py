import pytest

from app.core.errors import (
    SingleResultPerEvaluationError,
    ValidationError,
)
from app.domain.entities import (
    Evaluation,
    ImageAsset,
    ProcessingConfiguration,
    ProcessingResult,
)
from app.domain.enums import EvaluationPhase, ImageKind, ProcessingConfigurationStatus


def _evaluation(repositories, code: str = "EV-TEST-0001") -> Evaluation:
    return repositories.evaluation.create(
        Evaluation(evaluation_code=code, phase=EvaluationPhase.DEVELOPMENT)
    )


@pytest.fixture()
def evaluation(repositories):
    return _evaluation(repositories)


def _config(repositories) -> ProcessingConfiguration:
    return repositories.config.create(
        ProcessingConfiguration(
            version="1.0.0",
            status=ProcessingConfigurationStatus.DEVELOPMENT,
            segmentation_method="threshold",
        )
    )


def _image(repositories, evaluation, kind: ImageKind, file_name: str) -> ImageAsset:
    return repositories.image.create(
        ImageAsset(
            evaluation_id=evaluation.id,
            kind=kind,
            file_path=f"data/images/{file_name}",
            file_name=file_name,
        )
    )


@pytest.fixture()
def assets(repositories, evaluation):
    original = _image(repositories, evaluation, ImageKind.ORIGINAL, "original.jpg")
    mask = _image(repositories, evaluation, ImageKind.MASK, "mask.png")
    return original, mask


def _result(evaluation, config, assets, *, fluorescent, roi, fr):
    original, mask = assets
    return ProcessingResult(
        evaluation_id=evaluation.id,
        processing_configuration_id=config.id,
        original_image_id=original.id,
        mask_image_id=mask.id,
        fluorescent_pixels=fluorescent,
        roi_pixels=roi,
        fr_percent=fr,
    )


def test_create_valid_structural_result(repositories, evaluation, assets):
    config = _config(repositories)
    result = _result(evaluation, config, assets, fluorescent=50, roi=1000, fr=5.0)
    created = repositories.result.create(result)
    loaded = repositories.result.get_by_id(created.id)
    assert loaded is not None
    assert loaded.evaluation_id == evaluation.id
    assert loaded.roi_pixels == 1000
    assert loaded.fr_percent == 5.0


def test_single_official_result_per_evaluation(repositories, evaluation, assets):
    config = _config(repositories)
    repositories.result.create(
        _result(evaluation, config, assets, fluorescent=50, roi=1000, fr=5.0)
    )
    with pytest.raises(SingleResultPerEvaluationError):
        repositories.result.create(
            _result(evaluation, config, assets, fluorescent=60, roi=1000, fr=6.0)
        )


def test_rejects_negative_fluorescent_pixels(repositories, evaluation, assets):
    config = _config(repositories)
    with pytest.raises(ValidationError):
        repositories.result.create(
            _result(evaluation, config, assets, fluorescent=-1, roi=1000, fr=0.0)
        )


def test_rejects_non_positive_roi_pixels(repositories, evaluation, assets):
    config = _config(repositories)
    with pytest.raises(ValidationError):
        repositories.result.create(
            _result(evaluation, config, assets, fluorescent=0, roi=0, fr=0.0)
        )


def test_rejects_fluorescent_exceeding_roi(repositories, evaluation, assets):
    config = _config(repositories)
    with pytest.raises(ValidationError):
        repositories.result.create(
            _result(evaluation, config, assets, fluorescent=150, roi=100, fr=150.0)
        )


def test_rejects_negative_fr_percent(repositories, evaluation, assets):
    config = _config(repositories)
    with pytest.raises(ValidationError):
        repositories.result.create(
            _result(evaluation, config, assets, fluorescent=0, roi=100, fr=-1.0)
        )


def test_rejects_fr_percent_above_100(repositories, evaluation, assets):
    config = _config(repositories)
    with pytest.raises(ValidationError):
        repositories.result.create(
            _result(evaluation, config, assets, fluorescent=100, roi=100, fr=101.0)
        )
