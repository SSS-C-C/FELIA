import sqlite3
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.domain.entities import Evaluation
from app.domain.enums import EvaluationPhase
from app.main import create_app
from app.persistence.database import Database
from app.persistence.repositories.acquisition_metadata_repository import (
    AcquisitionMetadataRepository,
)
from app.persistence.repositories.device_configuration_repository import (
    DeviceConfigurationRepository,
)
from app.persistence.repositories.evaluation_repository import EvaluationRepository
from app.persistence.repositories.image_asset_repository import ImageAssetRepository
from app.persistence.repositories.processing_configuration_repository import (
    ProcessingConfigurationRepository,
)
from app.persistence.repositories.processing_result_repository import (
    ProcessingResultRepository,
)
from app.persistence.repositories.report_repository import ReportRepository
from app.persistence.repositories.validation_reference_repository import (
    ValidationReferenceRepository,
)


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app())


@pytest.fixture()
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "smfr_test.db"


@pytest.fixture()
def database(db_path: Path) -> Database:
    database = Database(db_path)
    database.initialize()
    return database


@pytest.fixture()
def connection(database: Database) -> Iterator[sqlite3.Connection]:
    connection = database.connect()
    yield connection
    connection.commit()
    connection.close()


@pytest.fixture()
def repositories(connection) -> SimpleNamespace:
    return SimpleNamespace(
        evaluation=EvaluationRepository(connection),
        image=ImageAssetRepository(connection),
        config=ProcessingConfigurationRepository(connection),
        result=ProcessingResultRepository(connection),
        validation=ValidationReferenceRepository(connection),
        acquisition=AcquisitionMetadataRepository(connection),
        report=ReportRepository(connection),
        device=DeviceConfigurationRepository(connection),
    )


@pytest.fixture()
def create_evaluation(repositories: SimpleNamespace):
    def _create(code: str = "EV-TEST-0001", phase: EvaluationPhase = EvaluationPhase.DEVELOPMENT, **kwargs) -> Evaluation:
        return repositories.evaluation.create(Evaluation(evaluation_code=code, phase=phase, **kwargs))

    return _create