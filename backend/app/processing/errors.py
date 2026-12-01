"""Errores específicos del pipeline de procesamiento (ETAPA 3).

Se REUTILIZAN las clases base de ``app/core/errors.py`` (SmfrError,
ValidationError, ProcessingError) en lugar de crear una jerarquía paralela.
Solo se añaden subclases específicas de las etapas de procesamiento.

Relación con la jerarquía existente (app/core/errors.py):
    SmfrError
    ├── ValidationError
    │     └── (esta etapa añade subclases concretas de validación)
    ├── ProcessingError
    │     └── (errores de ejecución de la etapa de procesamiento)
    └── ...

Nunca se define aquí un "ValidationError" o "ProcessingError" nuevo que
coloque el pipeline en otro árbol de errores.
"""

from app.core.errors import ProcessingError, ValidationError


class RoiRequiredError(ValidationError):
    """La ROI no fue seleccionada de forma explícita."""


class InvalidRoiError(ValidationError):
    """La configuración de ROI es inválida (p. ej. sin píxeles válidos)."""


class InvalidRoiForMeasurementError(InvalidRoiError):
    """La ROI no tiene píxeles válidos para realizar la medición."""


class MeasurementValidationError(ValidationError):
    """Los conteos provistos a la medición son inválidos o inconsistentes."""


class SegmentationRequiredError(ValidationError):
    """El método de segmentación no fue seleccionado de forma explícita."""


class UnsupportedSegmentationMethodError(ValidationError):
    """El método de segmentación solicitado no está soportado en ETAPA 3."""


class ThresholdNotAvailableError(ProcessingError):
    """Se solicitó un umbral pero el método no produce uno (p. ej. MASK_INPUT)."""


class MissingMaskInputError(ValidationError):
    """El método MASK_INPUT requiere una máscara de entrada explícita."""


class MorphologyNotConfiguredError(ValidationError):
    """Se solicitó aplicar morfología sin configuración explícita."""


class UnsupportedMorphologyOperationError(ValidationError):
    """La operación morfológica solicitada no está soportada."""


class ColorSpaceRequiredError(ValidationError):
    """El espacio de color no fue seleccionado de forma explícita."""


class UnsupportedColorSpaceError(ValidationError):
    """El espacio de color solicitado no está soportado."""


class ChannelRequiredError(ValidationError):
    """El canal a procesar no fue seleccionado de forma explícita."""


class UnsupportedChannelError(ValidationError):
    """El canal solicitado no está soportado."""


class PreprocessingRequiredError(ValidationError):
    """La etapa de preprocesamiento no fue definida de forma explícita."""


class UnsupportedPreprocessingError(ValidationError):
    """La operación de preprocesamiento solicitada no está soportada."""


class ImageSourceNotProvidedError(ProcessingError):
    """No se proveyó ninguna fuente de imagen al pipeline."""
