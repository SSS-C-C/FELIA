"""Etapas del pipeline (ETAPA 3)."""

from app.processing.stages.channel import select_channel
from app.processing.stages.color import SUPPORTED_COLOR_SPACES, transform_color_space
from app.processing.stages.measure import measure_fluorescent
from app.processing.stages.morphology import MORPHOLOGY_NONE, apply_morphology
from app.processing.stages.preprocessing import NO_OP, apply_preprocessing
from app.processing.stages.roi import build_roi_mask
from app.processing.stages.segmentation import segment

__all__ = [
    "select_channel",
    "SUPPORTED_COLOR_SPACES",
    "transform_color_space",
    "measure_fluorescent",
    "MORPHOLOGY_NONE",
    "apply_morphology",
    "NO_OP",
    "apply_preprocessing",
    "build_roi_mask",
    "segment",
]