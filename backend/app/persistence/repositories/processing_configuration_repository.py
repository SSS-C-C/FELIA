import json
import sqlite3

from app.core.errors import (
    ConfigurationVersionAlreadyExistsError,
    FrozenConfigurationError,
    NotFoundError,
    ValidationError,
)
from app.domain.entities import ProcessingConfiguration
from app.domain.enums import ProcessingConfigurationStatus
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp, utc_now

_JSON_COLUMNS = {
    "preprocessing": "preprocessing_json",
    "segmentation": "segmentation_json",
    "morphology": "morphology_json",
    "roi_config": "roi_config_json",
}

_EDITABLE_FIELDS = frozenset(
    {
        "description",
        "color_space",
        "channel",
        "preprocessing",
        "segmentation_method",
        "segmentation",
        "morphology",
        "roi_method",
        "roi_config",
        "software_version",
        "notes",
    }
)


def _dump(value) -> str | None:
    if value is None:
        return None
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _load(value: str | None):
    if value is None:
        return None
    return json.loads(value)


def _processing_configuration_from_row(row: sqlite3.Row) -> ProcessingConfiguration:
    return ProcessingConfiguration(
        id=row["id"],
        version=row["version"],
        status=ProcessingConfigurationStatus(row["status"]),
        created_at=parse_timestamp(row["created_at"]),
        description=row["description"],
        color_space=row["color_space"],
        channel=row["channel"],
        preprocessing=_load(row["preprocessing_json"]),
        segmentation_method=row["segmentation_method"],
        segmentation=_load(row["segmentation_json"]),
        morphology=_load(row["morphology_json"]),
        roi_method=row["roi_method"],
        roi_config=_load(row["roi_config_json"]),
        software_version=row["software_version"],
        notes=row["notes"],
    )


class ProcessingConfigurationRepository(BaseRepository):
    TABLE = "processing_configuration"

    def create(self, config: ProcessingConfiguration) -> ProcessingConfiguration:
        if self._fetch_one(
            "SELECT 1 FROM processing_configuration WHERE version = ?", (config.version,)
        ):
            raise ConfigurationVersionAlreadyExistsError(
                f"La versión de configuración ya existe: {config.version}"
            )
        values = {
            "id": config.id,
            "version": config.version,
            "status": config.status.value,
            "created_at": format_timestamp(config.created_at or utc_now()),
            "description": config.description,
            "color_space": config.color_space,
            "channel": config.channel,
            "preprocessing_json": _dump(config.preprocessing),
            "segmentation_method": config.segmentation_method,
            "segmentation_json": _dump(config.segmentation),
            "morphology_json": _dump(config.morphology),
            "roi_method": config.roi_method,
            "roi_config_json": _dump(config.roi_config),
            "software_version": config.software_version,
            "notes": config.notes,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(config.id)

    def get_by_id(self, config_id: str) -> ProcessingConfiguration | None:
        row = self._fetch_one(
            "SELECT * FROM processing_configuration WHERE id = ?", (config_id,)
        )
        return _processing_configuration_from_row(row) if row else None

    def get_by_version(self, version: str) -> ProcessingConfiguration | None:
        row = self._fetch_one(
            "SELECT * FROM processing_configuration WHERE version = ?", (version,)
        )
        return _processing_configuration_from_row(row) if row else None

    def list(
        self, *, status: ProcessingConfigurationStatus | str | None = None
    ) -> list[ProcessingConfiguration]:
        if status is None:
            rows = self._fetch_all(
                "SELECT * FROM processing_configuration ORDER BY created_at ASC"
            )
        else:
            status_value = status.value if isinstance(status, ProcessingConfigurationStatus) else status
            rows = self._fetch_all(
                "SELECT * FROM processing_configuration WHERE status = ? ORDER BY created_at ASC",
                (status_value,),
            )
        return [_processing_configuration_from_row(row) for row in rows]

    def freeze(self, config_id: str) -> ProcessingConfiguration:
        current = self.get_by_id(config_id)
        if current is None:
            raise NotFoundError(f"Configuración no encontrada: {config_id}")
        if current.status == ProcessingConfigurationStatus.FROZEN_FOR_VALIDATION:
            return current
        if current.status == ProcessingConfigurationStatus.RETIRED:
            raise ValidationError("Una configuración RETIRED no puede congelarse para validación")
        self._connection.execute(
            "UPDATE processing_configuration SET status = ? WHERE id = ?",
            (ProcessingConfigurationStatus.FROZEN_FOR_VALIDATION.value, config_id),
        )
        return self.get_by_id(config_id)

    def update(self, config_id: str, **changes) -> ProcessingConfiguration:
        current = self.get_by_id(config_id)
        if current is None:
            raise NotFoundError(f"Configuración no encontrada: {config_id}")
        if current.status == ProcessingConfigurationStatus.FROZEN_FOR_VALIDATION:
            raise FrozenConfigurationError(
                f"La configuración {current.version} está congelada y no puede modificarse in-place"
            )
        provided = {key: value for key, value in changes.items() if value is not None}
        unknown = set(provided) - _EDITABLE_FIELDS
        if unknown:
            raise ValidationError(f"Campos no editables: {sorted(unknown)}")
        if not provided:
            return current
        assignments: list[str] = []
        params: list[object] = []
        for field, value in provided.items():
            column = _JSON_COLUMNS.get(field, field)
            assignments.append(f"{column} = ?")
            params.append(_dump(value) if column in _JSON_COLUMNS.values() else value)
        params.append(config_id)
        self._connection.execute(
            f"UPDATE processing_configuration SET {', '.join(assignments)} WHERE id = ?",
            tuple(params),
        )
        return self.get_by_id(config_id)