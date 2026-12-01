from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import device, health, processing, reports, report_actual, evaluations_actual, drafts, gallery
from app.config.settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title="SMFR Backend",
        version=settings.app_version,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    application.include_router(health.router, prefix=settings.api_prefix)
    application.include_router(device.router, prefix=settings.api_prefix)
    application.include_router(reports.router, prefix=settings.api_prefix)
    application.include_router(report_actual.router, prefix=settings.api_prefix)
    application.include_router(processing.router, prefix=settings.api_prefix)
    application.include_router(evaluations_actual.router, prefix=settings.api_prefix)
    application.include_router(drafts.router, prefix=settings.api_prefix)
    application.include_router(gallery.router, prefix=settings.api_prefix)

    return application


app = create_app()