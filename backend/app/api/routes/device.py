"""Integración HTTP mínima con ESP32-CAM para pruebas de adquisición."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import JSONResponse
import httpx

from app.config.settings import get_settings

router = APIRouter(prefix="/device", tags=["device"])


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
