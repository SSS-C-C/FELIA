from app.domain.entities import DeviceConfiguration


def _device(device_name: str = "camara-prueba") -> DeviceConfiguration:
    return DeviceConfiguration(
        device_name=device_name, device_type="ESP32_CAM", enabled=True
    )


def test_create_and_retrieve_device(repositories):
    device = repositories.device.create(_device("esp32-cam-01"))
    loaded = repositories.device.get_by_id(device.id)
    assert loaded is not None
    assert loaded.device_name == "esp32-cam-01"
    assert loaded.device_type == "ESP32_CAM"
    assert loaded.enabled is True


def test_host_and_capture_endpoint_are_nullable(repositories):
    device = repositories.device.create(
        DeviceConfiguration(
            device_name="esp32-cam-02",
            device_type="ESP32_CAM",
            enabled=True,
            host=None,
            capture_endpoint=None,
        )
    )
    loaded = repositories.device.get_by_id(device.id)
    assert loaded is not None
    assert loaded.host is None
    assert loaded.capture_endpoint is None


def test_list_devices(repositories):
    repositories.device.create(_device("esp32-cam-a"))
    repositories.device.create(_device("esp32-cam-b"))
    devices = repositories.device.list_all()
    assert len(devices) == 2
