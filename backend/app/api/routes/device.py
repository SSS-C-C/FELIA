"""Integración HTTP mínima con ESP32-CAM para pruebas de adquisición."""
from __future__ import annotations

from pathlib import Path
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import JSONResponse
import httpx
from pydantic import BaseModel, Field

from app.config.settings import get_settings

router = APIRouter(prefix="/device", tags=["device"])


class DeviceConfigRequest(BaseModel):
    esp32_host: str | None = Field(default=None, max_length=255)
    esp32_capture_endpoint: str = Field(default="/capture", max_length=120)


class CameraSettingsRequest(BaseModel):
    lock_exposure: bool = True
    aec_value: int = Field(default=300, ge=0, le=1200)
    agc_gain: int = Field(default=4, ge=0, le=30)


def _normalize_host(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip().rstrip("/")
    if not cleaned:
        return None
    if not cleaned.startswith(("http://", "https://")):
        cleaned = f"http://{cleaned}"
    return cleaned


def _normalize_endpoint(value: str) -> str:
    cleaned = value.strip() or "/capture"
    return cleaned if cleaned.startswith("/") else f"/{cleaned}"


def _persist_env(env_path: Path, host: str | None, endpoint: str) -> None:
    lines: list[str] = []
    if env_path.is_file():
        lines = env_path.read_text(encoding="utf-8").splitlines()
    updated: dict[str, str] = {
        "SMFR_ESP32_HOST": host or "",
        "SMFR_ESP32_CAPTURE_ENDPOINT": endpoint,
    }
    seen: set[str] = set()
    output: list[str] = []
    for line in lines:
        key = line.split("=", 1)[0].strip() if "=" in line and not line.lstrip().startswith("#") else None
        if key in updated:
            output.append(f"{key}={updated[key]}")
            seen.add(key)
        else:
            output.append(line)
    for key, val in updated.items():
        if key not in seen:
            output.append(f"{key}={val}")
    env_path.parent.mkdir(parents=True, exist_ok=True)
    env_path.write_text("\n".join(output) + "\n", encoding="utf-8")


def _urls() -> tuple[str, str]:
    s = get_settings()
    if not s.esp32_host:
        raise HTTPException(status_code=503, detail="ESP32-CAM no configurada. Define SMFR_ESP32_HOST en backend/.env")
    base = s.esp32_host.rstrip("/")
    if not base.startswith(("http://", "https://")):
        base = f"http://{base}"
    endpoint = s.esp32_capture_endpoint if s.esp32_capture_endpoint.startswith("/") else f"/{s.esp32_capture_endpoint}"
    return base, base + endpoint


@router.get("/status")
def device_status() -> dict:
    s = get_settings()
    return {
        "configured": bool(s.esp32_host),
        "host": s.esp32_host,
        "capture_endpoint": s.esp32_capture_endpoint,
    }


@router.put("/config")
def update_device_config(req: DeviceConfigRequest) -> dict:
    s = get_settings()
    host = _normalize_host(req.esp32_host)
    endpoint = _normalize_endpoint(req.esp32_capture_endpoint)
    s.esp32_host = host
    s.esp32_capture_endpoint = endpoint
    _persist_env(s.project_root / "backend" / ".env", host, endpoint)
    return {
        "configured": bool(s.esp32_host),
        "host": s.esp32_host,
        "capture_endpoint": s.esp32_capture_endpoint,
    }


@router.post("/camera/settings")
def update_camera_settings(req: CameraSettingsRequest) -> dict:
    base, _ = _urls()
    params = {
        "lock": 1 if req.lock_exposure else 0,
        "aec_value": req.aec_value,
        "agc_gain": req.agc_gain,
    }
    try:
        r = httpx.get(f"{base}/settings", params=params, timeout=4.0)
        r.raise_for_status()
        try:
            payload = r.json()
        except ValueError:
            payload = {"raw": r.text[:200]}
        return {"applied": True, "device": payload}
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail=f"No se pudo configurar la exposición en ESP32-CAM: {exc}") from exc


@router.post("/test")
def test_device() -> dict:
    base, _ = _urls()
    try:
        r = httpx.get(f"{base}/status", timeout=3.0)
        r.raise_for_status()
        try:
            payload = r.json()
        except ValueError:
            payload = {"raw": r.text[:200]}
        return {"reachable": True, "device": payload}
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail=f"No se pudo contactar la ESP32-CAM: {exc}") from exc


@router.get("/capture")
def capture_device() -> Response:
    _, capture_url = _urls()
    try:
        r = httpx.get(capture_url, timeout=10.0)
        r.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail=f"Falló la captura ESP32-CAM: {exc}") from exc
    content_type = r.headers.get("content-type", "image/jpeg")
    if not content_type.startswith("image/"):
        raise HTTPException(status_code=502, detail="La ESP32-CAM no devolvió una imagen")
    return Response(content=r.content, media_type=content_type, headers={"Cache-Control": "no-store"})


@router.get("/preview")
def preview_device() -> Response:
    """Compatibilidad con las pruebas de vista previa existentes."""
    if not get_settings().esp32_host:
        return JSONResponse(status_code=409, content={"error": {"code": "DEVICE_NOT_CONFIGURED", "message": "Configura la dirección de la ESP32-CAM antes de solicitar la vista previa."}})
    return capture_device()
