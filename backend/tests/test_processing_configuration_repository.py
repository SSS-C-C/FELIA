import pytest

from app.core.errors import (
    ConfigurationVersionAlreadyExistsError,
    FrozenConfigurationError,
    NotFoundError,
    ValidationError,
)
from app.domain.entities import ProcessingConfiguration
from app.domain.enums import ProcessingConfigurationStatus


def _config(version: str = "1.0.0") -> ProcessingConfiguration:
    return ProcessingConfiguration(version=version)


def test_create_and_retrieve_configuration(repositories):
    config = repositories.config.create(_config("1.0.0"))
    loaded = repositories.config.get_by_version("1.0.0")
    assert loaded is not None
    assert loaded.id == config.id
    assert loaded.version == "1.0.0"


def test_version_must_be_unique(repositories):
    repositories.config.create(_config("2.0.0"))
    with pytest.raises(ConfigurationVersionAlreadyExistsError):
        repositories.config.create(_config("2.0.0"))


def test_status_defaults_to_development(repositories):
    config = repositories.config.create(_config("3.0.0"))
    assert config.status == ProcessingConfigurationStatus.DEVELOPMENT


def test_freeze_moves_to_frozen_for_validation(repositories):
    config = repositories.config.create(_config("4.0.0"))
    frozen = repositories.config.freeze(config.id)
    assert frozen.status == ProcessingConfigurationStatus.FROZEN_FOR_VALIDATION


def test_update_on_frozen_configuration_rejected(repositories):
    config = repositories.config.create(_config("5.0.0"))
    repositories.config.freeze(config.id)
    with pytest.raises(FrozenConfigurationError):
        repositories.config.update(config.id, description="cambio no permitido")
