"""Persistencia local de evaluaciones experimentales reales, separada de datos demo."""
import base64
import binascii
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.api.routes.report_actual import ReportRequest, current_report_pdf
from app.config.settings import get_settings

router = APIRouter(prefix='/evaluations', tags=['evaluations'])


def _paths():
    base = get_settings().data_dir / 'saved_evaluations'
    base.mkdir(parents=True, exist_ok=True)
    return base, get_settings().database_path


def _use_postgres() -> bool:
    url = get_settings().database_url
    return bool(url and url.strip().startswith(("postgres://", "postgresql://")))


def _pg_connect():
    import psycopg
    from psycopg.rows import dict_row

    conn = psycopg.connect(get_settings().database_url, row_factory=dict_row)
    conn.execute('''CREATE TABLE IF NOT EXISTS saved_evaluations (
      id TEXT PRIMARY KEY, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
      establishment TEXT NOT NULL, area TEXT NOT NULL, surface TEXT NOT NULL,
      fr_before DOUBLE PRECISION NOT NULL, fr_after DOUBLE PRECISION NOT NULL,
      reduction DOUBLE PRECISION, metadata_json JSONB NOT NULL)''')
    return conn


def _db():
    _, path = _paths()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('''CREATE TABLE IF NOT EXISTS saved_evaluations (
      id TEXT PRIMARY KEY, created_at TEXT NOT NULL, establishment TEXT NOT NULL,
      area TEXT NOT NULL, surface TEXT NOT NULL, fr_before REAL NOT NULL,
      fr_after REAL NOT NULL, reduction REAL, metadata_json TEXT NOT NULL)''')
    return db


def _serialize_row(row: dict) -> dict:
    created = row.get('created_at')
    if hasattr(created, 'isoformat'):
        row['created_at'] = created.isoformat()
    return row


def _parse_metadata(raw) -> dict:
    return raw if isinstance(raw, dict) else json.loads(raw)


def _decode(value: str) -> bytes:
    raw = value.split(',', 1)[-1]
    if len(raw) > 10_000_000:
        raise HTTPException(413, 'Imagen demasiado grande')
    try:
        content = base64.b64decode(raw, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(422, 'Imagen codificada incorrectamente') from exc
    if not content or len(content) > 7_500_000:
        raise HTTPException(422, 'Imagen vacía o demasiado grande')
    return content


@router.post('', status_code=201)
def save_evaluation(data: ReportRequest):
    if not all([data.establishment.strip(), data.area.strip(), data.location.strip(),
                data.surface.strip(), data.operator.strip()]):
        raise HTTPException(422, 'Completa los datos obligatorios antes de guardar')
    base, _ = _paths()
    record_id = uuid4().hex
    folder = base / record_id
    folder.mkdir()
    payload = data.model_dump()
    images = {}
    try:
        for stage in ('before', 'after'):
            for key in ('original', 'mask_png', 'overlay_png'):
                content = _decode(payload[stage][key])
                extension = ('png' if content.startswith(b'\x89PNG\r\n\x1a\n') else 'jpg') if key == 'original' else 'png'
                filename = f'{stage}_{key}.{extension}'
                (folder / filename).write_bytes(content)
                images[f'{stage}_{key}'] = filename
                del payload[stage][key]
        payload['images'] = images
        created = datetime.now(timezone.utc).isoformat()
        metadata_str = json.dumps(payload, ensure_ascii=False)
        if _use_postgres():
            with _pg_connect() as db:
                db.execute('''INSERT INTO saved_evaluations
                    (id, created_at, establishment, area, surface, fr_before, fr_after, reduction, metadata_json)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)''',
                    (record_id, created, data.establishment, data.area, data.surface,
                     data.before.fr_percent, data.after.fr_percent,
                     data.reduction_percent, metadata_str))
        else:
            with _db() as db:
                db.execute('''INSERT INTO saved_evaluations
                    (id, created_at, establishment, area, surface, fr_before, fr_after, reduction, metadata_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                    (record_id, created, data.establishment, data.area, data.surface,
                     data.before.fr_percent, data.after.fr_percent,
                     data.reduction_percent, metadata_str))
    except Exception:
        import shutil
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return {'id': record_id, 'created_at': created, 'message': 'Evaluación guardada localmente'}


@router.get('')
def list_evaluations():
    if _use_postgres():
        with _pg_connect() as db:
            records = db.execute('''SELECT id, created_at, establishment, area, surface,
                     fr_before, fr_after, reduction FROM saved_evaluations
                     ORDER BY created_at DESC''').fetchall()
        return [_serialize_row(dict(r)) for r in records]
    with _db() as db:
        records = db.execute('''SELECT id, created_at, establishment, area, surface,
                 fr_before, fr_after, reduction FROM saved_evaluations
                 ORDER BY created_at DESC''').fetchall()
    return [dict(r) for r in records]


def _validate_id(record_id: str) -> None:
    if len(record_id) != 32 or any(c not in '0123456789abcdef' for c in record_id):
        raise HTTPException(422, 'Identificador de evaluación inválido')


def _record(record_id: str):
    _validate_id(record_id)
    if _use_postgres():
        with _pg_connect() as db:
            record = db.execute('SELECT * FROM saved_evaluations WHERE id=%s', (record_id,)).fetchone()
    else:
        with _db() as db:
            record = db.execute('SELECT * FROM saved_evaluations WHERE id=?', (record_id,)).fetchone()
    if record is None:
        raise HTTPException(404, 'Evaluación no encontrada')
    return _serialize_row(dict(record))


@router.get('/{record_id}')
def get_evaluation(record_id: str):
    row = _record(record_id)
    payload = _parse_metadata(row.pop('metadata_json'))
    return {**row, 'data': payload,
            'image_urls': {key: f'/api/evaluations/{record_id}/images/{key}'
                           for key in payload['images']}}


@router.get('/{record_id}/images/{image_key}')
def get_image(record_id: str, image_key: str):
    row = _record(record_id)
    payload = _parse_metadata(row['metadata_json'])
    filename = payload['images'].get(image_key)
    if not filename:
        raise HTTPException(404, 'Imagen no encontrada')
    base, _ = _paths()
    file = base / record_id / filename
    if not file.is_file():
        raise HTTPException(404, 'Archivo de imagen no encontrado')
    return FileResponse(file, media_type='image/jpeg' if filename.endswith('.jpg') else 'image/png')


@router.get('/{record_id}/pdf')
def saved_pdf(record_id: str):
    row = _record(record_id)
    payload = _parse_metadata(row['metadata_json'])
    base, _ = _paths()
    for stage in ('before', 'after'):
        for key in ('original', 'mask_png', 'overlay_png'):
            filename = payload['images'][f'{stage}_{key}']
            path = base / record_id / filename
            if not path.is_file():
                raise HTTPException(404, 'Falta evidencia visual de esta evaluación')
            payload[stage][key] = base64.b64encode(path.read_bytes()).decode('ascii')
    payload.pop('images', None)
    return current_report_pdf(ReportRequest.model_validate(payload))


@router.delete('/{record_id}', status_code=204)
def delete_evaluation(record_id: str):
    """Borra un registro y sus evidencias locales, tras confirmación en la interfaz."""
    import shutil
    _record(record_id)
    if _use_postgres():
        with _pg_connect() as db:
            db.execute('DELETE FROM saved_evaluations WHERE id=%s', (record_id,))
    else:
        with _db() as db:
            db.execute('DELETE FROM saved_evaluations WHERE id=?', (record_id,))
    base, _ = _paths()
    shutil.rmtree(base / record_id, ignore_errors=True)
    return None
