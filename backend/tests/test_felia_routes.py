"""Pruebas de integración para las rutas activas de FELIA."""
from __future__ import annotations

import base64
from pathlib import Path

import cv2
import numpy as np
import pytest

from app.config.settings import get_settings


def _encode_png(image: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", image)
    assert ok
    return base64.b64encode(buf.tobytes()).decode("ascii")


def _synthetic_pair() -> tuple[str, str]:
    before = np.zeros((100, 100, 3), dtype=np.uint8)
    before[20:60, 20:60] = (0, 240, 0)  # Verde fluorescente en BGR
    after = np.zeros((100, 100, 3), dtype=np.uint8)
    after[20:40, 20:40] = (0, 240, 0)  # Menor área fluorescente
    return _encode_png(before), _encode_png(after)


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "project_root", tmp_path)
    monkeypatch.setattr(settings, "data_dir", tmp_path / "data")
    monkeypatch.setattr(settings, "database_dir", tmp_path / "data" / "database")
    monkeypatch.setattr(settings, "esp32_host", None)
    monkeypatch.setattr(settings, "esp32_capture_endpoint", "/capture")
    (tmp_path / "backend").mkdir(parents=True, exist_ok=True)
    return settings


def test_compare_whole_circle_and_rectangle_roi(client):
    before_b64, after_b64 = _synthetic_pair()

    whole = client.post("/api/processing/compare", json={
        "before_base64": before_b64,
        "after_base64": after_b64,
        "roi_method": "WHOLE_IMAGE",
        "marker_color": "green",
    })
    assert whole.status_code == 200
    data = whole.json()
    assert data["roi_pixels"] == 10000
    assert data["before"]["fluorescent_pixels"] > data["after"]["fluorescent_pixels"]
    assert data["reduction_percent"] > 0

    circle = client.post("/api/processing/compare", json={
        "before_base64": before_b64,
        "after_base64": after_b64,
        "roi_method": "CIRCLE",
        "roi_config": {"cx": 40, "cy": 40, "radius": 20},
        "marker_color": "green",
    })
    assert circle.status_code == 200
    assert 0 < circle.json()["roi_pixels"] < 10000

    rect = client.post("/api/processing/compare", json={
        "before_base64": before_b64,
        "after_base64": after_b64,
        "roi_method": "RECTANGLE",
        "roi_config": {"x": 20, "y": 20, "w": 40, "h": 40},
        "marker_color": "green",
    })
    assert rect.status_code == 200
    assert rect.json()["roi_pixels"] == 1600


def test_drafts_lifecycle(client, isolated_env):
    before_b64, _ = _synthetic_pair()
    created = client.post("/api/drafts", json={
        "step": 1,
        "form": {"establishment": "Hospital Test", "area": "UCI", "surface": "Baranda"},
        "before_base64": before_b64,
        "after_base64": None,
    })
    assert created.status_code == 200
    draft_id = created.json()["id"]

    listed = client.get("/api/drafts")
    assert listed.status_code == 200
    assert any(item["id"] == draft_id for item in listed.json())

    loaded = client.get(f"/api/drafts/{draft_id}")
    assert loaded.status_code == 200
    assert loaded.json()["form"]["establishment"] == "Hospital Test"

    deleted = client.delete(f"/api/drafts/{draft_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/drafts/{draft_id}").status_code == 404


def test_evaluations_and_pdf_lifecycle(client, isolated_env):
    before_b64, after_b64 = _synthetic_pair()
    comp = client.post("/api/processing/compare", json={
        "before_base64": before_b64,
        "after_base64": after_b64,
        "roi_method": "WHOLE_IMAGE",
        "marker_color": "green",
    }).json()

    payload = {
        "establishment": "Clínica Central",
        "area": "Quirófano",
        "location": "Sala 2",
        "surface": "Mesa",
        "operator": "Ana",
        "notes": "Prueba de integración",
        "before": {
            "fr_percent": comp["before"]["fr_percent"],
            "fluorescent_pixels": comp["before"]["fluorescent_pixels"],
            "original": before_b64,
            "mask_png": comp["before"]["mask_png"],
            "overlay_png": comp["before"]["overlay_png"],
        },
        "after": {
            "fr_percent": comp["after"]["fr_percent"],
            "fluorescent_pixels": comp["after"]["fluorescent_pixels"],
            "original": after_b64,
            "mask_png": comp["after"]["mask_png"],
            "overlay_png": comp["after"]["overlay_png"],
        },
        "roi_pixels": comp["roi_pixels"],
        "threshold_used": int(comp["threshold_used"]),
        "reduction_percent": comp["reduction_percent"],
        "color_space": comp["configuration_used"]["color_space"],
        "channel": comp["configuration_used"]["channel"],
        "roi_method": comp["configuration_used"]["roi_method"],
        "marker_color": "green",
    }

    pdf_res = client.post("/api/reports/current/pdf", json=payload)
    assert pdf_res.status_code == 200
    assert pdf_res.content.startswith(b"%PDF")

    saved = client.post("/api/evaluations", json=payload)
    assert saved.status_code == 201
    eval_id = saved.json()["id"]

    assert client.get("/api/evaluations/invalid-id").status_code == 422
    detail = client.get(f"/api/evaluations/{eval_id}")
    assert detail.status_code == 200
    assert detail.json()["establishment"] == "Clínica Central"

    saved_pdf = client.get(f"/api/evaluations/{eval_id}/pdf")
    assert saved_pdf.status_code == 200
    assert saved_pdf.content.startswith(b"%PDF")

    assert client.delete(f"/api/evaluations/{eval_id}").status_code == 204
    assert client.get(f"/api/evaluations/{eval_id}").status_code == 404


def test_device_config_update(client, isolated_env):
    res = client.put("/api/device/config", json={
        "esp32_host": "192.168.1.55",
        "esp32_capture_endpoint": "capture",
    })
    assert res.status_code == 200
    body = res.json()
    assert body["configured"] is True
    assert body["host"] == "http://192.168.1.55"
    assert body["capture_endpoint"] == "/capture"
    env_text = (isolated_env.project_root / "backend" / ".env").read_text(encoding="utf-8")
    assert "SMFR_ESP32_HOST=http://192.168.1.55" in env_text


def test_gallery_lifecycle(client, isolated_env):
    before_b64, _ = _synthetic_pair()
    created = client.post("/api/gallery", json={
        "image_base64": before_b64,
        "label": "Baranda UCI",
        "stage_hint": "before",
    })
    assert created.status_code == 201
    photo_id = created.json()["id"]

    listed = client.get("/api/gallery")
    assert listed.status_code == 200
    assert any(item["id"] == photo_id and item["label"] == "Baranda UCI" for item in listed.json())

    img_res = client.get(f"/api/gallery/{photo_id}/image")
    assert img_res.status_code == 200
    assert img_res.headers["content-type"] == "image/png"

    assert client.delete(f"/api/gallery/{photo_id}").status_code == 204
    assert client.get(f"/api/gallery/{photo_id}/image").status_code == 404
