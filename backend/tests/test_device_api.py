from app.config.settings import get_settings


def test_device_status_reports_not_configured_without_host(client, monkeypatch):
    monkeypatch.delenv("SMFR_DEVICE_HOST", raising=False)
    get_settings.cache_clear()
    response = client.get("/api/device/status")
    assert response.status_code == 200
    assert response.json()["configured"] is False
    get_settings.cache_clear()


def test_device_preview_requires_configuration(client, monkeypatch):
    monkeypatch.delenv("SMFR_DEVICE_HOST", raising=False)
    get_settings.cache_clear()
    response = client.get("/api/device/preview")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DEVICE_NOT_CONFIGURED"
    get_settings.cache_clear()
