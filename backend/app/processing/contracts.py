"""Contratos de entrada del pipeline (ETAPA 3).

El pipeline es AGNÓSTICO respecto al origen de la imagen (Decisión aprobada):
recibe un ``np.ndarray`` y no conoce cámaras, archivos ni PIL.

Se expone ``ImageSource`` como un Protocol opcional para que etapas futuras
(persistencia/captura) puedan implementar fuentes concretas
(``FileImageSource``, ``ESP32CameraSource``) SIN tocar el pipeline. En
ETAPA 3 NO se incluye NINGUNA implementación concreta (no se simula ESP32,
no se leen archivos reales de validación).
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

import numpy as np

__all__ = ["ImageSource", "FluorescencePipeline", "PipelineStage"]


@runtime_checkable
class ImageSource(Protocol):
    """Abstracción de una fuente de imagen (sin implementaciones en ETAPA 3)."""

    def read(self) -> np.ndarray:
        """Devuelve la imagen como ndarray (origen desconocido para pipeline)."""
        ...


class PipelineStage(Protocol):
    """Etapa unitaria del pipeline (transformación determinista).

    ``identity`` permite validar que una etapa "no-op" deje intacta la
    entrada (p. ej. morfología NONE o preprocesamiento NO_OP).
    """

    def apply(self, value: np.ndarray) -> np.ndarray:
        ...


class FluorescencePipeline(Protocol):
    """Contrato del pipeline de fluorescencia (ETAPA 3)."""

    def run(self, image: np.ndarray, params: object) -> object:
        """Ejecuta el pipeline y devuelve un ``ProcessingOutput``."""
        ...