import pytest

from app.domain.entities import ImageAsset
from app.domain.enums import ImageKind


def _asset(evaluation_id: str, kind: ImageKind = ImageKind.ORIGINAL, file_name: str = "original.jpg") -> ImageAsset:
    return ImageAsset(
        evaluation_id=evaluation_id,
        kind=kind,
        file_path=f"data/images/{file_name}",
        file_name=file_name,
    )


def test_create_and_retrieve_image_asset(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-IMG-0001")
    asset = repositories.image.create(_asset(evaluation.id))
    loaded = repositories.image.get_by_id(asset.id)
    assert loaded is not None
    assert loaded.id == asset.id
    assert loaded.evaluation_id == evaluation.id
    assert loaded.kind == ImageKind.ORIGINAL
    assert loaded.file_name == "original.jpg"


def test_image_asset_kind_preserved(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-IMG-0002")
    overlay = repositories.image.create(
        _asset(evaluation.id, kind=ImageKind.OVERLAY, file_name="overlay.png")
    )
    loaded = repositories.image.get_by_id(overlay.id)
    assert loaded is not None
    assert loaded.kind == ImageKind.OVERLAY


def test_list_by_evaluation_orders_by_created_at(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-IMG-0003")
    first = repositories.image.create(_asset(evaluation.id, file_name="a.jpg"))
    second = repositories.image.create(_asset(evaluation.id, file_name="b.jpg"))
    assets = repositories.image.list_by_evaluation(evaluation.id)
    assert [a.id for a in assets] == [first.id, second.id]


def test_get_original_returns_original_first(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-IMG-0004")
    mask = repositories.image.create(
        _asset(evaluation.id, kind=ImageKind.MASK, file_name="mask.png")
    )
    original = repositories.image.create(
        _asset(evaluation.id, kind=ImageKind.ORIGINAL, file_name="original.jpg")
    )
    found = repositories.image.get_original(evaluation.id)
    assert found is not None
    assert found.id == original.id
    assert found.id != mask.id


def test_original_image_not_stored_as_blob(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-IMG-0005")
    asset = repositories.image.create(_asset(evaluation.id))
    loaded = repositories.image.get_by_id(asset.id)
    assert loaded is not None
    assert loaded.file_path.endswith(".jpg")
    assert loaded.mime_type is None  # no se inventa mime/kind de imagen de análisis


def test_image_asset_source_image_link(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-IMG-0006")
    original = repositories.image.create(_asset(evaluation.id))
    derived = repositories.image.create(
        ImageAsset(
            evaluation_id=evaluation.id,
            kind=ImageKind.MASK,
            file_path="data/images/mask.png",
            file_name="mask.png",
            source_image_id=original.id,
        )
    )
    loaded = repositories.image.get_by_id(derived.id)
    assert loaded is not None
    assert loaded.source_image_id == original.id
