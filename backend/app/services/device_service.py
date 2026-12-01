"""Integración HTTP mínima con ESP32-CAM para pruebas de adquisición.

No contiene lógica científica. El host/endpoint se configuran por variables de
entorno y nunca se inventan desde el backend.
"""
from __future__ import annotations

from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class DeviceNotConfiguredError(RuntimeError):
    pass


class DeviceUnavailableError(RuntimeError):
    pass


@dataclass(frozen=True)
class DeviceHttpConfig:
    host: str | None
    capture_endpoint: str = "/capture"
    status_endpoint: str = "/status"
    timeout_seconds: float = 5.0

    def url(self, endpoint: str) -> str:
        if not self.host or not self.host.strip():
            raise DeviceNotConfiguredError("ESP32-CAM no configurada. Define SMFR_DEVICE_HOST.")
        base = self.host.strip().rstrip("/")
        if not base.startswith(("http://", "https://")):
            base = f"http://{base}"
        return f"{base}/{endpoint.lstrip('/')}"


def _get(config: DeviceHttpConfig, endpoint: str) -> tuple[bytes, str | None]:
    try:
        request = Request(config.url(endpoint), method="GET")
        with urlopen(request, timeout=config.timeout_seconds) as response:
            return response.read(), response.headers.get("Content-Type")
    except DeviceNotConfiguredError:
        raise
    except (HTTPError, URLError, TimeoutError, OSError) as exc:
        raise DeviceUnavailableError(f"No fue posible comunicarse con ESP32-CAM: {exc}") from exc


def test_device(config: DeviceHttpConfig) -> bool:
    _get(config, config.status_endpoint)
    return True


def capture_jpeg(config: DeviceHttpConfig) -> bytes:
    body, content_type = _get(config, config.capture_endpoint)
    if not body:
        raise DeviceUnavailableError("ESP32-CAM devolvió una captura vacía.")
    if content_type and "image/jpeg" not in content_type.lower():
        raise DeviceUnavailableError(
            f"ESP32-CAM respondió {content_type!r}; se esperaba image/jpeg."
        )
    return body
