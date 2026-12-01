import pytest

from app.core.errors import ValidationError
from app.domain.entities import AcquisitionMetadata


def _metadata(evaluation_id: str, **kwargs) -> AcquisitionMetadata:
    return AcquisitionMetadata(evaluation_id=evaluation_id, **kwargs)


def test_create_and_retrieve_acquisition_metadata(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-ACQ-0001")
    metadata = repositories.acquisition.create(_metadata(evaluation.id))
    loaded = repositories.acquisition.get_by_id(metadata.id)
    assert loaded is not None
    assert loaded.evaluation_id == evaluation.id


def test_metadata_links_to_evaluation(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-ACQ-0002")
    metadata = repositories.acquisition.create(_metadata(evaluation.id))
    by_evaluation = repositories.acquisition.get_by_evaluation(evaluation.id)
    assert by_evaluation is not None
    assert by_evaluation.id == metadata.id


def test_optional_metadata_fields_are_nullable(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-ACQ-0003")
    metadata = repositories.acquisition.create(
        _metadata(evaluation.id, camera_model=None, image_format=None, distance_mm=None)
    )
    loaded = repositories.acquisition.get_by_id(metadata.id)
    assert loaded is not None
    assert loaded.camera_model is None
    assert loaded.image_format is None
    assert loaded.distance_mm is None


def test_rejects_second_metadata_for_same_evaluation(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-ACQ-0004")
    repositories.acquisition.create(_metadata(evaluation.id))
    with pytest.raises(ValidationError):
        repositories.acquisition.create(_metadata(evaluation.id))
