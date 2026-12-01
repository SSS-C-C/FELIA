from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SMFR_",
        env_file=PROJECT_ROOT / "backend" / ".env",
        extra="ignore",
    )

    app_name: str = "smfr-backend"
    app_version: str = "0.1.0"
    api_prefix: str = "/api"
    debug: bool = False

    # Configuración técnica de adquisición. Vacía por defecto: no se inventa IP física.
    esp32_host: str | None = None
    esp32_capture_endpoint: str = "/capture"
    database_url: str | None = None

    project_root: Path = PROJECT_ROOT
    data_dir: Path = PROJECT_ROOT / "data"
    database_dir: Path = data_dir / "database"
    images_dir: Path = data_dir / "images"
    originals_dir: Path = images_dir / "originals"
    masks_dir: Path = images_dir / "masks"
    overlays_dir: Path = images_dir / "overlays"
    reports_dir: Path = data_dir / "reports"

    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ]

    def data_directories(self) -> list[Path]:
        return [
            self.database_dir,
            self.originals_dir,
            self.masks_dir,
            self.overlays_dir,
            self.reports_dir,
        ]

    @property
    def database_path(self) -> Path:
        return self.database_dir / "smfr.db"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    for directory in settings.data_directories():
        directory.mkdir(parents=True, exist_ok=True)
    return settings