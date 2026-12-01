import sqlite3

from app.core.errors import SingleResultPerEvaluationError, ValidationError
from app.domain.entities import ProcessingResult
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp, utc_now


def _processing_result_from_row(row: sqlite3.Row) -> ProcessingResult:
    return ProcessingResult(
        id=row["id"],
        evaluation_id=row["evaluation_id"],
        processing_configuration_id=row["processing_configuration_id"],
        original_image_id=row["original_image_id"],
        mask_image_id=row["mask_image_id"],
        overlay_image_id=row["overlay_image_id"],
        fluorescent_pixels=row["fluorescent_pixels"],
        roi_pixels=row["roi_pixels"],
        fr_percent=row["fr_percent"],
        threshold_used=row["threshold_used"],
        processing_time_ms=row["processing_time_ms"],
        processed_at=parse_timestamp(row["processed_at"]),
        algorithm_notes=row["algorithm_notes"],
    )


class ProcessingResultRepository(BaseRepository):
    TABLE = "processing_result"

    @staticmethod
    def validate_counts(
        fluorescent_pixels: int, roi_pixels: int, fr_percent: float, processing_time_ms: float | None
    ) -> None:
        if fluorescent_pixels < 0:
            raise ValidationError("fluorescent_pixels no puede ser negativo")
        if roi_pixels <= 0:
            raise ValidationError("roi_pixels debe ser mayor que cero")
        if fluorescent_pixels > roi_pixels:
            raise ValidationError("fluorescent_pixels no puede superar roi_pixels")
        if not (0 <= fr_percent <= 100):
            raise ValidationError("fr_percent debe estar entre 0 y 100")
        if processing_time_ms is not None and processing_time_ms < 0:
            raise ValidationError("processing_time_ms no puede ser negativo")

    def create(self, result: ProcessingResult) -> ProcessingResult:
        self.validate_counts(
            result.fluorescent_pixels,
            result.roi_pixels,
            result.fr_percent,
            result.processing_time_ms,
        )
        if self.get_by_evaluation(result.evaluation_id) is not None:
            raise SingleResultPerEvaluationError(
                f"La evaluación {result.evaluation_id} ya tiene un resultado oficial"
            )
        values = {
            "id": result.id,
            "evaluation_id": result.evaluation_id,
            "processing_configuration_id": result.processing_configuration_id,
            "original_image_id": result.original_image_id,
            "mask_image_id": result.mask_image_id,
            "overlay_image_id": result.overlay_image_id,
            "fluorescent_pixels": result.fluorescent_pixels,
            "roi_pixels": result.roi_pixels,
            "fr_percent": result.fr_percent,
            "threshold_used": result.threshold_used,
            "processing_time_ms": result.processing_time_ms,
            "processed_at": format_timestamp(result.processed_at or utc_now()),
            "algorithm_notes": result.algorithm_notes,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(result.id)

    def get_by_id(self, result_id: str) -> ProcessingResult | None:
        row = self._fetch_one("SELECT * FROM processing_result WHERE id = ?", (result_id,))
        return _processing_result_from_row(row) if row else None

    def get_by_evaluation(self, evaluation_id: str) -> ProcessingResult | None:
        row = self._fetch_one(
            "SELECT * FROM processing_result WHERE evaluation_id = ?", (evaluation_id,)
        )
        return _processing_result_from_row(row) if row else None