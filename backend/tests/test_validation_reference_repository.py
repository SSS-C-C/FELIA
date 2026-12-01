import pytest

from app.domain.entities import Evaluation, ValidationReference
from app.domain.enums import EvaluationPhase


def _evaluation(repositories, code: str = "EV-TEST-0001") -> Evaluation:
    return repositories.evaluation.create(
        Evaluation(evaluation_code=code, phase=EvaluationPhase.TECHNICAL_VALIDATION)
    )


def test_validation_reference_create_and_retrieve(repositories):
    evaluation = _evaluation(repositories)
    reference = repositories.validation.create(
        ValidationReference(
            evaluation_id=evaluation.id,
            reference_type="MANUAL_COUNT",
            domain_description="descripción del dominio",
            procedure_description="descripción del procedimiento",
        )
    )
    loaded = repositories.validation.get_by_id(reference.id)
    assert loaded is not None
    assert loaded.evaluation_id == evaluation.id
    assert loaded.reference_type == "MANUAL_COUNT"


def test_validation_reference_links_to_evaluation(repositories):
    evaluation = _evaluation(repositories, "EV-TEST-0002")
    reference = repositories.validation.create(
        ValidationReference(
            evaluation_id=evaluation.id,
            reference_type="MANUAL_COUNT",
            domain_description="descripción",
            procedure_description="procedimiento",
        )
    )
    by_evaluation = repositories.validation.get_by_evaluation(evaluation.id)
    assert by_evaluation is not None
    assert by_evaluation.id == reference.id


def test_fr_reference_percent_nullable(repositories):
    evaluation = _evaluation(repositories, "EV-TEST-0003")
    reference = repositories.validation.create(
        ValidationReference(
            evaluation_id=evaluation.id,
            reference_type="MANUAL_COUNT",
            domain_description="descripción",
            procedure_description="procedimiento",
            fr_reference_percent=None,
        )
    )
    loaded = repositories.validation.get_by_id(reference.id)
    assert loaded is not None
    assert loaded.fr_reference_percent is None


def test_reference_mask_path_nullable(repositories):
    evaluation = _evaluation(repositories, "EV-TEST-0004")
    reference = repositories.validation.create(
        ValidationReference(
            evaluation_id=evaluation.id,
            reference_type="MANUAL_COUNT",
            domain_description="descripción",
            procedure_description="procedimiento",
            reference_mask_path=None,
        )
    )
    loaded = repositories.validation.get_by_id(reference.id)
    assert loaded is not None
    assert loaded.reference_mask_path is None


def test_validation_reference_does_not_calculate_metrics(repositories):
    evaluation = _evaluation(repositories, "EV-TEST-0005")
    reference = repositories.validation.create(
        ValidationReference(
            evaluation_id=evaluation.id,
            reference_type="MANUAL_COUNT",
            domain_description="descripción",
            procedure_description="procedimiento",
            fr_reference_percent=42.0,
            notes="solo referencia, sin calcular",
        )
    )
    loaded = repositories.validation.get_by_id(reference.id)
    assert loaded is not None
    assert loaded.fr_reference_percent == 42.0
