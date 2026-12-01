import json
import sqlite3

from app.core.errors import ValidationError
from app.domain.entities import AcquisitionMetadata
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp


def _acquisition_metadata_from_row(row: sqlite3.Row) -> AcquisitionMetadata:
    captured_at = row["captured_at"]
    return AcquisitionMetadata(
        id=row["id"],
        evaluation_id=row["evaluation_id"],
        captured_at=parse_timestamp(captured_at) if captured_at else None,
        camera_model=row["camera_model"],
        image_format=row["image_format"],
        distance_mm=row["distance_mm"],
        geometry_notes=row["geometry_notes"],
        illumination_notes=row["illumination_notes"],
        ambient_light_notes=row["ambient_light_notes"],
        camera_settings=json.loads(row["camera_settings_json"]) if row["camera_settings_json"] else None,
        electrical_config_notes=row["electrical_config_notes"],
        marker_application_notes=row["marker_application_notes"],
        removal_notes=row["removal_notes"],
    )


class AcquisitionMetadataRepository(BaseRepository):
    TABLE = "acquisition_metadata"

    def create(self, metadata: AcquisitionMetadata) -> AcquisitionMetadata:
        if self.get_by_evaluation(metadata.evaluation_id) is not None:
            raise ValidationError(
                f"La evaluación {metadata.evaluation_id} ya tiene metadatos de adquisición"
            )
        values = {
            "id": metadata.id,
            "evaluation_id": metadata.evaluation_id,
            "captured_at": format_timestamp(metadata.captured_at) if metadata.captured_at else None,
            "camera_model": metadata.camera_model,
            "image_format": metadata.image_format,
            "distance_mm": metadata.distance_mm,
            "geometry_notes": metadata.geometry_notes,
            "illumination_notes": metadata.illumination_notes,
            "ambient_light_notes": metadata.ambient_light_notes,
            "camera_settings_json": (
                json.dumps(metadata.camera_settings, ensure_ascii=False, sort_keys=True)
                if metadata.camera_settings is not None
                else None
            ),
            "electrical_config_notes": metadata.electrical_config_notes,
            "marker_application_notes": metadata.marker_application_notes,
            "removal_notes": metadata.removal_notes,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(metadata.id)

    def get_by_id(self, metadata_id: str) -> AcquisitionMetadata | None:
        row = self._fetch_one(
            "SELECT * FROM acquisition_metadata WHERE id = ?", (metadata_id,)
        )
        return _acquisition_metadata_from_row(row) if row else None

    def get_by_evaluation(self, evaluation_id: str) -> AcquisitionMetadata | None:
        row = self._fetch_one(
            "SELECT * FROM acquisition_metadata WHERE evaluation_id = ?", (evaluation_id,)
        )
        return _acquisition_metadata_from_row(row) if row else None