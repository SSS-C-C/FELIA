from app.domain.entities import Evaluation
from app.domain.enums import (
    AcquisitionSource,
    EvaluationPhase,
    EvaluationStatus,
    FunctionalStage,
)
from app.persistence.time import utc_now


def test_create_evaluation_generates_code_and_filters(repositories, create_evaluation):
    evaluation = create_evaluation(code="EV-TEST-1001")

    assert evaluation.id
    assert evaluation.evaluation_code == "EV-TEST-1001"
    assert evaluation.phase == EvaluationPhase.DEVELOPMENT
    assert evaluation.status == EvaluationStatus.DRAFT
    assert evaluation.created_at is not None

    from_db = repositories.evaluation.get_by_id(evaluation.id)
    assert from_db is not None
    assert from_db.evaluation_code == "EV-TEST-1001"


def test_create_evaluation_rejects_duplicate_code(repositories, create_evaluation):
    create_evaluation(code="EV-TEST-2001")
    from app.core.errors import EvaluationCodeAlreadyExistsError

    try:
        create_evaluation(code="EV-TEST-2001")
    except EvaluationCodeAlreadyExistsError:
        pass
    else:
        raise AssertionError("Se esperaba EvaluationCodeAlreadyExistsError")


def test_next_evaluation_code_increments_real_format(repositories, create_evaluation):
    year = utc_now().year
    create_evaluation(code=f"EV-{year}-0005")
    create_evaluation(code=f"EV-{year}-0007")
    from app.persistence.repositories.evaluation_repository import next_evaluation_code

    code = next_evaluation_code(repositories.evaluation._connection, prefix="EV")
    assert code == f"EV-{year}-0008"


def test_update_metadata_edits_only_allowed_fields(repositories, create_evaluation):
    evaluation = create_evaluation()
    updated = repositories.evaluation.update_metadata(
        evaluation.id,
        evaluator_name="Dra. Ana Pérez",
        institution="Hospital Nacional",
    )
    assert updated.evaluator_name == "Dra. Ana Pérez"
    assert updated.institution == "Hospital Nacional"


def test_update_metadata_rejects_unknown_fields(repositories, create_evaluation):
    evaluation = create_evaluation()
    from app.core.errors import ValidationError

    try:
        repositories.evaluation.update_metadata(evaluation.id, id="otro-id")
    except ValidationError:
        pass
    else:
        raise AssertionError("Se esperaba ValidationError")


def test_status_transitions_follow_state_machine(repositories, create_evaluation):
    evaluation = create_evaluation()
    from app.core.errors import InvalidStatusTransitionError

    acquired = repositories.evaluation.update_status(
        evaluation.id, EvaluationStatus.IMAGE_ACQUIRED
    )
    assert acquired.status == EvaluationStatus.IMAGE_ACQUIRED

    processed = repositories.evaluation.update_status(
        evaluation.id, EvaluationStatus.PROCESSED
    )
    assert processed.status == EvaluationStatus.PROCESSED

    saved = repositories.evaluation.update_status(evaluation.id, EvaluationStatus.SAVED)
    assert saved.status == EvaluationStatus.SAVED

    report = repositories.evaluation.update_status(
        evaluation.id, EvaluationStatus.REPORT_GENERATED
    )
    assert report.status == EvaluationStatus.REPORT_GENERATED

    try:
        repositories.evaluation.update_status(evaluation.id, EvaluationStatus.IMAGE_ACQUIRED)
    except InvalidStatusTransitionError:
        pass
    else:
        raise AssertionError("Se esperaba InvalidStatusTransitionError")
