import sqlite3

from app.core.errors import NotFoundError, ValidationError
from app.domain.entities import DeviceConfiguration
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp, utc_now

_EDITABLE_FIELDS = frozenset(
    {
        "device_name",
        "device_type",
        "host",
        "capture_endpoint",
        "enabled",
        "notes",
    }
)


def _device_configuration_from_row(row: sqlite3.Row) -> DeviceConfiguration:
    return DeviceConfiguration(
        id=row["id"],
        device_name=row["device_name"],
        device_type=row["device_type"],
        host=row["host"],
        capture_endpoint=row["capture_endpoint"],
        enabled=bool(row["enabled"]),
        created_at=parse_timestamp(row["created_at"]),
        updated_at=parse_timestamp(row["updated_at"]),
        notes=row["notes"],
    )


class DeviceConfigurationRepository(BaseRepository):
    TABLE = "device_configuration"

    def create(self, device: DeviceConfiguration) -> DeviceConfiguration:
        now = utc_now()
        values = {
            "id": device.id,
            "device_name": device.device_name,
            "device_type": device.device_type,
            "host": device.host,
            "capture_endpoint": device.capture_endpoint,
            "enabled": int(device.enabled),
            "created_at": format_timestamp(device.created_at or now),
            "updated_at": format_timestamp(device.updated_at or now),
            "notes": device.notes,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(device.id)

    def get_by_id(self, device_id: str) -> DeviceConfiguration | None:
        row = self._fetch_one(
            "SELECT * FROM device_configuration WHERE id = ?", (device_id,)
        )
        return _device_configuration_from_row(row) if row else None

    def list_all(self) -> list[DeviceConfiguration]:
        rows = self._fetch_all("SELECT * FROM device_configuration ORDER BY created_at ASC")
        return [_device_configuration_from_row(row) for row in rows]

    def update(self, device_id: str, **changes) -> DeviceConfiguration:
        current = self.get_by_id(device_id)
        if current is None:
            raise NotFoundError(f"Dispositivo no encontrado: {device_id}")
        provided = {key: value for key, value in changes.items() if value is not None}
        unknown = set(provided) - _EDITABLE_FIELDS
        if unknown:
            raise ValidationError(f"Campos no editables: {sorted(unknown)}")
        if not provided:
            return current
        assignments = [f"{field} = ?" for field in provided]
        params: list[object] = [int(value) if key == "enabled" else value for key, value in provided.items()]
        params.append(format_timestamp(utc_now()))
        params.append(device_id)
        self._connection.execute(
            f"UPDATE device_configuration SET {', '.join(assignments)}, updated_at = ? WHERE id = ?",
            tuple(params),
        )
        return self.get_by_id(device_id)