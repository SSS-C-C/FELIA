"""Parámetros explícitos del pipeline (ETAPA 3).

``ProcessingParams`` es un DTO que declara TODOS los parámetros que el
pipeline necesita, de forma EXPLÍCITA (decisiones aprobadas):

- ROI: es obligatorio seleccionar un método de ROI (no hay default).
- Segmentación: es obligatorio seleccionar un método (no hay default).
- Morfología: ``None`` por defecto = NO se aplica (solo se activa con
  configuración explícita).
- Color: ``color_space`` y ``channel`` se declaran; no se asume HSV ni S.
- Preprocesamiento: ``None`` / ``"NO_OP"`` por defecto (explícito).

``from_entity`` mapea desde una ``ProcessingConfiguration`` persistida. Toda
validación es ESTRICTA: cualquier campo ausente produce un error explícito
(``ValidationError`` de la jerarquía existente), nunca un default inventado.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from app.domain.entities import ProcessingConfiguration
from app.processing.errors import (
    ChannelRequiredError,
    RoiRequiredError,
    SegmentationRequiredError,
)
from app.processing.stages.channel import select_channel
from app.processing.stages.color import transform_color_space
from app.processing.stages.segmentation import SUPPORTED_SEGMENTATION_METHODS

__all__ = ["ProcessingParams"]

SUPPORTED_PREPROCESSING = frozenset({"NO_OP"})


@dataclass
class ProcessingParams:
    """Parámetros explícitos e inmutables para una ejecución del pipeline.

    Todos los campos que el pipeline interpreta:

    color_space : str | None      obligatorio (o "NO_TRANSFORM" explícito)
    source_color_space : str | None
    channel : int | None          obligatorio si la imagen es multicanal
    roi_method : str | None       obligatorio (WHOLE_IMAGE/CIRCLE/ELLIPSE)
    roi_config : dict | None
    segmentation_method : str | None   obligatorio (OTSU/MASK_INPUT)
    segmentation_config : dict | None
    morphology : object | None    None = desactivada (por defecto)
    preprocessing : object | None None/"NO_OP" = sin preprocesado
    classification_mask : np.ndarray | None  solo MASK_INPUT
    """

    roi_method: str | None
    segmentation_method: str | None
    color_space: str | None
    source_color_space: str | None = None
    channel: int | None = None
    roi_config: dict | None = None
    segmentation_config: dict | None = None
    morphology: object | None = None
    preprocessing: object | None = None
    classification_mask: "object | None" = None  # np.ndarray, solo MASK_INPUT
    notes: list[str] = field(default_factory=list)

    def validate(self) -> None:
        """Valida que los campos críticos estén declarados explícitamente."""
        if self.roi_method is None:
            raise RoiRequiredError(
                "Se requiere un método de ROI explícito; no hay ROI por defecto."
            )
        if self.segmentation_method is None:
            raise SegmentationRequiredError(
                "Se requiere un método de segmentación explícito; no hay "
                "método por defecto."
            )
        if self.segmentation_method not in SUPPORTED_SEGMENTATION_METHODS:
            from app.processing.errors import (
                UnsupportedSegmentationMethodError,
            )

            raise UnsupportedSegmentationMethodError(
                f"Método de segmentación no soportado: "
                f"{self.segmentation_method!r}."
            )
        if self.color_space is None:
            from app.processing.errors import ColorSpaceRequiredError

            raise ColorSpaceRequiredError(
                "Se requiere un espacio de color destino explícito; no se "
                "asume HSV ni otro por defecto."
            )
        # NOTA: la exigencia de canal depende de la dimensionalidad real de la
        # imagen tras la etapa de color (el pipeline la verifica): si la imagen
        # llegó en GRAY 2D no hay canales que seleccionar; si es multicanal y
        # el método requiere 2D (OTSU), el canal debe declararse. Aquí no se
        # exige nada incondicionalmente para no inventar una regla.

    @classmethod
    def from_entity(cls, config: ProcessingConfiguration) -> "ProcessingParams":
        """Construye parámetros desde una ``ProcessingConfiguration``.

        Mapeo:
            roi_method            -> config.roi_method
            roi_config            -> config.roi_config
            segmentation_method    -> config.segmentation_method
            segmentation_config    -> config.segmentation
            color_space            -> config.color_space
            channel                -> config.channel (si es int; 0-3 básico)
            morphology            -> config.morphology
            preprocessing        -> config.preprocessing
        """
        channel = _parse_channel(config.channel)
        params = cls(
            roi_method=config.roi_method,
            roi_config=config.roi_config,
            segmentation_method=config.segmentation_method,
            segmentation_config=config.segmentation,
            color_space=config.color_space,
            channel=channel,
            morphology=config.morphology,
            preprocessing=config.preprocessing,
            classification_mask=None,
            notes=[
                "Construido desde ProcessingConfiguration "
                f"(version={config.version}, status={config.status.value})."
            ],
        )
        params.validate()
        return params


def _parse_channel(raw: str | None) -> int | None:
    """Convierte ``channel`` persistido (string "0".."2") a int o None."""
    if raw is None:
        return None
    try:
        return int(raw)
    except (TypeError, ValueError):
        raise ChannelRequiredError(
            f"channel persistido no es un índice entero válido: {raw!r}."
        )


# Re-export para quien quiera validar la dimensionalidad del canal antes del
# pipeline.
__all__ += ["select_channel", "transform_color_space"]