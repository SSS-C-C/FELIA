import sqlite3

from app.core.errors import ValidationError
from app.domain.entities import ValidationReference
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp, utc_now


def _validation_reference_from_row(row: sqlite3.Row) -> ValidationReference:
    return ValidationReference(
        id=row["id"],
        evaluation_id=row["evaluation_id"],
        reference_type=row["reference_type"],
        fr_reference_percent=row["fr_reference_percent"],
        reference_mask_path=row["reference_mask_path"],
        domain_description=row["domain_description"],
        procedure_description=row["procedure_description"],
        created_at=parse_timestamp(row["created_at"]),
        notes=row["notes"],
    )


class ValidationReferenceRepository(BaseRepository):
    TABLE = "validation_reference"

    def create(self, reference: ValidationReference) -> ValidationReference:
        if reference.fr_reference_percent is not None and not (
            0 <= reference.fr_reference_percent <= 100
        ):
            raise ValidationError("fr_reference_percent debe estar entre 0 y 100 o ser nulo")
        if self.get_by_evaluation(reference.evaluation_id) is not None:
            raise ValidationError(
                f"La evaluación {reference.evaluation_id} ya tiene una referencia de validación"
            )
        values = {
            "id": reference.id,
            "evaluation_id": reference.evaluation_id,
            "reference_type": reference.reference_type,
            "fr_reference_percent": reference.fr_reference_percent,
            "reference_mask_path": reference.reference_mask_path,
            "domain_description": reference.domain_description,
            "procedure_description": reference.procedure_description,
            "created_at": format_timestamp(reference.created_at or utc_now()),
            "notes": reference.notes,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(reference.id)

    def get_by_id(self, reference_id: str) -> ValidationReference | None:
        row = self._fetch_one(
            "SELECT * FROM validation_reference WHERE id = ?", (reference_id,)
        )
        return _validation_reference_from_row(row) if row else None

    def get_by_evaluation(self, evaluation_id: str) -> ValidationReference | None:
        row = self._fetch_one(
            "SELECT * FROM validation_reference WHERE evaluation_id = ?", (evaluation_id,)
        )
        return _validation_reference_from_row(row) if row else None