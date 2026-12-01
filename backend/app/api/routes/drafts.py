"""Borradores recuperables, aislados de las evaluaciones terminadas."""
import json
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.config.settings import get_settings

router = APIRouter(prefix='/drafts', tags=['drafts'])

class Draft(BaseModel):
    id: str | None = None
    step: int = Field(ge=0, le=4)
    form: dict[str, str]
    before_base64: str | None = None
    after_base64: str | None = None


def directory():
    path = get_settings().data_dir / 'drafts'
    path.mkdir(parents=True, exist_ok=True)
    return path


def path_for(identifier: str):
    if len(identifier) != 32 or any(c not in '0123456789abcdef' for c in identifier):
        raise HTTPException(422, 'Identificador de borrador inválido')
    return directory() / f'{identifier}.json'

@router.post('')
def save_draft(draft: Draft):
    from app.api.routes.evaluations_actual import _decode
    for image in (draft.before_base64, draft.after_base64):
        if image:
            _decode(image)
    identifier = draft.id or uuid4().hex
    file = path_for(identifier)
    document = {**draft.model_dump(), 'id': identifier, 'updated_at': datetime.now(timezone.utc).isoformat()}
    temp = file.with_suffix('.tmp')
    temp.write_text(json.dumps(document, ensure_ascii=False), encoding='utf-8')
    temp.replace(file)
    return {'id': identifier, 'updated_at': document['updated_at']}

@router.get('')
def list_drafts():
    items = []
    for file in directory().glob('*.json'):
        try:
            data = json.loads(file.read_text(encoding='utf-8'))
            items.append({'id': data['id'], 'updated_at': data['updated_at'], 'form': data['form'], 'step': data['step']})
        except (KeyError, ValueError):
            continue
    return sorted(items, key=lambda item: item['updated_at'], reverse=True)

@router.get('/{identifier}')
def get_draft(identifier: str):
    file = path_for(identifier)
    if not file.is_file():
        raise HTTPException(404, 'Borrador no encontrado')
    return json.loads(file.read_text(encoding='utf-8'))

@router.delete('/{identifier}', status_code=204)
def delete_draft(identifier: str):
    path_for(identifier).unlink(missing_ok=True)
