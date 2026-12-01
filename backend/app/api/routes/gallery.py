"""Galería local de fotografías de muestras, independiente de evaluaciones."""
from __future__ import annotations

import base64
import binascii
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.config.settings import get_settings

router = APIRouter(prefix="/gallery", tags=["gallery"])


class GalleryItemCreate(BaseModel):
    image_base64: str
    label: str = Field(default="", max_length=160)
    stage_hint: str = Field(default="unknown", pattern="^(before|after|unknown)$")


def _gallery_dir() -> Path:
    path = get_settings().data_dir / "gallery"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _validate_id(photo_id: str) -> None:
    if len(photo_id) != 32 or any(c not in "0123456789abcdef" for c in photo_id):
        raise HTTPException(422, "Identificador de foto inválido")


def _decode_image(value: str) -> bytes:
    raw = value.split(",", 1)[-1]
    if len(raw) > 12_000_000:
        raise HTTPException(413, "Imagen demasiado grande")
    try:
        content = base64.b64decode(raw, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(422, "Imagen codificada incorrectamente") from exc
    if not content or len(content) > 9_000_000:
        raise HTTPException(422, "Imagen vacía o demasiado grande")
    return content


@router.post("", status_code=201)
def create_gallery_item(payload: GalleryItemCreate) -> dict:
    content = _decode_image(payload.image_base64)
    is_png = content.startswith(b"\x89PNG\r\n\x1a\n")
    ext = "png" if is_png else "jpg"
    mime_type = "image/png" if is_png else "image/jpeg"

    photo_id = uuid4().hex
    root = _gallery_dir()
    image_filename = f"{photo_id}.{ext}"
    image_path = root / image_filename
    meta_path = root / f"{photo_id}.json"

    created_at = datetime.now(timezone.utc).isoformat()
    label = payload.label.strip() or f"Muestra {created_at[:10]}"
    document = {
        "id": photo_id,
        "label": label,
        "stage_hint": payload.stage_hint,
        "created_at": created_at,
        "filename": image_filename,
        "mime_type": mime_type,
    }

    image_path.write_bytes(content)
    tmp_meta = meta_path.with_suffix(".tmp")
    tmp_meta.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    tmp_meta.replace(meta_path)

    return {
        "id": photo_id,
        "label": label,
        "stage_hint": payload.stage_hint,
        "created_at": created_at,
        "image_url": f"/api/gallery/{photo_id}/image",
    }


@router.get("")
def list_gallery_items() -> list[dict]:
    items = []
    for meta_file in _gallery_dir().glob("*.json"):
        try:
            data = json.loads(meta_file.read_text(encoding="utf-8"))
            photo_id = data["id"]
            if not (_gallery_dir() / data["filename"]).is_file():
                continue
            items.append({
                "id": photo_id,
                "label": data.get("label", "Muestra"),
                "stage_hint": data.get("stage_hint", "unknown"),
                "created_at": data["created_at"],
                "image_url": f"/api/gallery/{photo_id}/image",
            })
        except (KeyError, ValueError):
            continue
    return sorted(items, key=lambda item: item["created_at"], reverse=True)


@router.get("/{photo_id}/image")
def get_gallery_image(photo_id: str) -> FileResponse:
    _validate_id(photo_id)
    meta_path = _gallery_dir() / f"{photo_id}.json"
    if not meta_path.is_file():
        raise HTTPException(404, "Foto de galería no encontrada")
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    image_path = _gallery_dir() / data["filename"]
    if not image_path.is_file():
        raise HTTPException(404, "Archivo de imagen no encontrado")
    return FileResponse(
        image_path,
        media_type=data.get("mime_type", "image/jpeg"),
        headers={"Cache-Control": "no-store"},
    )


@router.delete("/{photo_id}", status_code=204)
def delete_gallery_item(photo_id: str) -> None:
    _validate_id(photo_id)
    meta_path = _gallery_dir() / f"{photo_id}.json"
    if meta_path.is_file():
        try:
            data = json.loads(meta_path.read_text(encoding="utf-8"))
            filename = data.get("filename")
            if filename:
                (_gallery_dir() / filename).unlink(missing_ok=True)
        except ValueError:
            pass
        meta_path.unlink(missing_ok=True)
    return None
