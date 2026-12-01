import sqlite3

from app.core.errors import (
    EvaluationCodeAlreadyExistsError,
    EvaluationNotFoundError,
    InvalidStatusTransitionError,
    ValidationError,
)
from app.domain.entities import Evaluation
from app.domain.enums import AcquisitionSource, EvaluationPhase, EvaluationStatus, FunctionalStage
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp, utc_now

_NEXT_STATUS: dict[EvaluationStatus, frozenset[EvaluationStatus]] = {
    EvaluationStatus.DRAFT: frozenset({EvaluationStatus.IMAGE_ACQUIRED}),
    EvaluationStatus.IMAGE_ACQUIRED: frozenset({EvaluationStatus.PROCESSED}),
    EvaluationStatus.PROCESSED: frozenset({EvaluationStatus.SAVED}),
    EvaluationStatus.SAVED: frozenset({EvaluationStatus.REPORT_GENERATED}),
    EvaluationStatus.REPORT_GENERATED: frozenset(),
}

_METADATA_FIELDS = frozenset(
    {
        "acquisition_source",
        "evaluator_name",
        "evaluator_role",
        "institution",
        "establishment",
        "service",
        "sector",
        "area",
        "surface_type",
        "evaluation_point",
        "marker_name",
        "comparison_group_id",
        "functional_stage",
        "notes",
        "incidents",
    }
)


def _value_or_none(value):
    if value is None:
        return None
    if isinstance(value, (AcquisitionSource, FunctionalStage)):
        return value.value
    return value


def next_evaluation_code(
    connection: sqlite3.Connection, *, prefix: str = "EV", year: int | None = None
) -> str:
    target_year = year or utc_now().year
    rows = connection.execute(
        "SELECT evaluation_code FROM evaluation WHERE evaluation_code LIKE ?",
        (f"{prefix}-{target_year}-%",),
    ).fetchall()
    numbers: list[int] = []
    for row in rows:
        try:
            numbers.append(int(row["evaluation_code"].rsplit("-", 1)[1]))
        except (IndexError, ValueError):
            continue
    return f"{prefix}-{target_year}-{max(numbers, default=0) + 1:04d}"


def _evaluation_from_row(row: sqlite3.Row) -> Evaluation:
    return Evaluation(
        id=row["id"],
        evaluation_code=row["evaluation_code"],
        created_at=parse_timestamp(row["created_at"]),
        updated_at=parse_timestamp(row["updated_at"]),
        phase=EvaluationPhase(row["phase"]),
        status=EvaluationStatus(row["status"]),
        acquisition_source=(
            AcquisitionSource(row["acquisition_source"]) if row["acquisition_source"] else None
        ),
        evaluator_name=row["evaluator_name"],
        evaluator_role=row["evaluator_role"],
        institution=row["institution"],
        establishment=row["establishment"],
        service=row["service"],
        sector=row["sector"],
        area=row["area"],
        surface_type=row["surface_type"],
        evaluation_point=row["evaluation_point"],
        marker_name=row["marker_name"],
        comparison_group_id=row["comparison_group_id"],
        functional_stage=(
            FunctionalStage(row["functional_stage"]) if row["functional_stage"] else None
        ),
        notes=row["notes"],
        incidents=row["incidents"],
    )


class EvaluationRepository(BaseRepository):
    TABLE = "evaluation"

    def create(self, evaluation: Evaluation) -> Evaluation:
        if self._fetch_one(
            "SELECT 1 FROM evaluation WHERE evaluation_code = ?", (evaluation.evaluation_code,)
        ):
            raise EvaluationCodeAlreadyExistsError(
                f"El código de evaluación ya existe: {evaluation.evaluation_code}"
            )
        now = utc_now()
        created_at = evaluation.created_at or now
        updated_at = evaluation.updated_at or now
        values = {
            "id": evaluation.id,
            "evaluation_code": evaluation.evaluation_code,
            "created_at": format_timestamp(created_at),
            "updated_at": format_timestamp(updated_at),
            "phase": evaluation.phase.value,
            "status": evaluation.status.value,
            "acquisition_source": _value_or_none(evaluation.acquisition_source),
            "evaluator_name": evaluation.evaluator_name,
            "evaluator_role": evaluation.evaluator_role,
            "institution": evaluation.institution,
            "establishment": evaluation.establishment,
            "service": evaluation.service,
            "sector": evaluation.sector,
            "area": evaluation.area,
            "surface_type": evaluation.surface_type,
            "evaluation_point": evaluation.evaluation_point,
            "marker_name": evaluation.marker_name,
            "comparison_group_id": evaluation.comparison_group_id,
            "functional_stage": _value_or_none(evaluation.functional_stage),
            "notes": evaluation.notes,
            "incidents": evaluation.incidents,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(evaluation.id)

    def get_by_id(self, evaluation_id: str) -> Evaluation | None:
        row = self._fetch_one(
            "SELECT * FROM evaluation WHERE id = ?", (evaluation_id,)
        )
        return _evaluation_from_row(row) if row else None

    def list(
        self,
        *,
        phase: EvaluationPhase | str | None = None,
        establishment: str | None = None,
        service: str | None = None,
        surface_type: str | None = None,
        limit: int = 200,
        offset: int = 0,
    ) -> list[Evaluation]:
        conditions: list[str] = []
        params: list[object] = []
        if phase is not None:
            conditions.append("phase = ?")
            params.append(phase.value if isinstance(phase, EvaluationPhase) else phase)
        if establishment is not None:
            conditions.append("establishment = ?")
            params.append(establishment)
        if service is not None:
            conditions.append("service = ?")
            params.append(service)
        if surface_type is not None:
            conditions.append("surface_type = ?")
            params.append(surface_type)
        where = f" WHERE {' AND '.join(conditions)}" if conditions else ""
        params.extend([limit, offset])
        rows = self._fetch_all(
            f"SELECT * FROM evaluation{where} ORDER BY created_at DESC, evaluation_code DESC LIMIT ? OFFSET ?",
            tuple(params),
        )
        return [_evaluation_from_row(row) for row in rows]

    def update_metadata(self, evaluation_id: str, **changes) -> Evaluation:
        current = self.get_by_id(evaluation_id)
        if current is None:
            raise EvaluationNotFoundError(f"Evaluación no encontrada: {evaluation_id}")
        unknown = set(changes) - _METADATA_FIELDS
        if unknown:
            raise ValidationError(f"Campos no editables: {sorted(unknown)}")
        assignments = [f"{field} = ?" for field in changes]
        params: list[object] = [_value_or_none(value) for value in changes.values()]
        params.append(format_timestamp(utc_now()))
        params.append(evaluation_id)
        self._connection.execute(
            f"UPDATE evaluation SET {', '.join(assignments)}, updated_at = ? WHERE id = ?",
            tuple(params),
        )
        return self.get_by_id(evaluation_id)

    def update_status(self, evaluation_id: str, new_status: EvaluationStatus) -> Evaluation:
        current = self.get_by_id(evaluation_id)
        if current is None:
            raise EvaluationNotFoundError(f"Evaluación no encontrada: {evaluation_id}")
        if current.status == new_status:
            return current
        allowed = _NEXT_STATUS[current.status]
        if new_status not in allowed:
            raise InvalidStatusTransitionError(
                f"Transición de estado no permitida: {current.status.value} -> {new_status.value}"
            )
        self._connection.execute(
            "UPDATE evaluation SET status = ?, updated_at = ? WHERE id = ?",
            (new_status.value, format_timestamp(utc_now()), evaluation_id),
        )
        return self.get_by_id(evaluation_id)