"""Paquete de procesamiento de fluorescencia (ETAPA 3).

Solo pipeline computacional en memoria. Nada de I/O, cámara, persistencia ni
PIL: la entrada es un ``np.ndarray`` y la salida un ``ProcessingOutput``.
"""

from app.processing.errors import (
    ChannelRequiredError,
    ColorSpaceRequiredError,
    ImageSourceNotProvidedError,
    InvalidRoiError,
    MeasurementValidationError,
    MissingMaskInputError,
    MorphologyNotConfiguredError,
    RoiRequiredError,
    SegmentationRequiredError,
    UnsupportedSegmentationMethodError,
)
from app.processing.fr import compute_fr
from app.processing.outputs import ProcessingOutput
from app.processing.params import ProcessingParams
from app.processing.pipeline import ProcessingPipeline, run_pipeline

__all__ = [
    "ProcessingOutput",
    "ProcessingParams",
    "ProcessingPipeline",
    "run_pipeline",
    "compute_fr",
    "RoiRequiredError",
    "InvalidRoiError",
    "SegmentationRequiredError",
    "UnsupportedSegmentationMethodError",
    "MissingMaskInputError",
    "MorphologyNotConfiguredError",
    "ColorSpaceRequiredError",
    "ChannelRequiredError",
    "MeasurementValidationError",
    "ImageSourceNotProvidedError",
]