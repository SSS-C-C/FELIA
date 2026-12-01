import sqlite3

from app.core.errors import ImageNotFoundError
from app.domain.entities import ImageAsset
from app.domain.enums import ImageKind
from app.persistence.repositories.base import BaseRepository
from app.persistence.time import format_timestamp, parse_timestamp, utc_now


def _image_asset_from_row(row: sqlite3.Row) -> ImageAsset:
    return ImageAsset(
        id=row["id"],
        evaluation_id=row["evaluation_id"],
        kind=ImageKind(row["kind"]),
        file_path=row["file_path"],
        file_name=row["file_name"],
        mime_type=row["mime_type"],
        width_px=row["width_px"],
        height_px=row["height_px"],
        created_at=parse_timestamp(row["created_at"]),
        source_image_id=row["source_image_id"],
        notes=row["notes"],
    )


class ImageAssetRepository(BaseRepository):
    TABLE = "image_asset"

    def create(self, asset: ImageAsset) -> ImageAsset:
        values = {
            "id": asset.id,
            "evaluation_id": asset.evaluation_id,
            "kind": asset.kind.value,
            "file_path": asset.file_path,
            "file_name": asset.file_name,
            "mime_type": asset.mime_type,
            "width_px": asset.width_px,
            "height_px": asset.height_px,
            "created_at": format_timestamp(asset.created_at or utc_now()),
            "source_image_id": asset.source_image_id,
            "notes": asset.notes,
        }
        self._insert(self.TABLE, values)
        return self.get_by_id(asset.id)

    def get_by_id(self, image_id: str) -> ImageAsset | None:
        row = self._fetch_one("SELECT * FROM image_asset WHERE id = ?", (image_id,))
        return _image_asset_from_row(row) if row else None

    def list_by_evaluation(self, evaluation_id: str) -> list[ImageAsset]:
        rows = self._fetch_all(
            "SELECT * FROM image_asset WHERE evaluation_id = ? ORDER BY created_at ASC",
            (evaluation_id,),
        )
        return [_image_asset_from_row(row) for row in rows]

    def get_original(self, evaluation_id: str) -> ImageAsset | None:
        row = self._fetch_one(
            "SELECT * FROM image_asset WHERE evaluation_id = ? AND kind = 'ORIGINAL' "
            "ORDER BY created_at ASC LIMIT 1",
            (evaluation_id,),
        )
        return _image_asset_from_row(row) if row else None

    def update_notes(self, image_id: str, notes: str | None) -> ImageAsset:
        current = self.get_by_id(image_id)
        if current is None:
            raise ImageNotFoundError(f"Imagen no encontrada: {image_id}")
        self._connection.execute(
            "UPDATE image_asset SET notes = ? WHERE id = ?", (notes, image_id)
        )
        return self.get_by_id(image_id)