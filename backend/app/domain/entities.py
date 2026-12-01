from dataclasses import dataclass, field
from datetime import datetime

from app.domain.enums import (
    AcquisitionSource,
    EvaluationPhase,
    EvaluationStatus,
    FunctionalStage,
    ImageKind,
    ProcessingConfigurationStatus,
)


def _new_id() -> str:
    from uuid import uuid4

    return str(uuid4())


@dataclass
class Evaluation:
    evaluation_code: str
    phase: EvaluationPhase
    id: str = field(default_factory=_new_id)
    created_at: datetime | None = None
    updated_at: datetime | None = None
    status: EvaluationStatus = EvaluationStatus.DRAFT
    acquisition_source: AcquisitionSource | None = None
    evaluator_name: str | None = None
    evaluator_role: str | None = None
    institution: str | None = None
    establishment: str | None = None
    service: str | None = None
    sector: str | None = None
    area: str | None = None
    surface_type: str | None = None
    evaluation_point: str | None = None
    marker_name: str | None = None
    comparison_group_id: str | None = None
    functional_stage: FunctionalStage | None = None
    notes: str | None = None
    incidents: str | None = None


@dataclass
class ImageAsset:
    kind: ImageKind
    evaluation_id: str
    file_path: str
    file_name: str
    id: str = field(default_factory=_new_id)
    created_at: datetime | None = None
    mime_type: str | None = None
    width_px: int | None = None
    height_px: int | None = None
    source_image_id: str | None = None
    notes: str | None = None


@dataclass
class ProcessingConfiguration:
    version: str
    status: ProcessingConfigurationStatus = ProcessingConfigurationStatus.DEVELOPMENT
    id: str = field(default_factory=_new_id)
    created_at: datetime | None = None
    description: str | None = None
    color_space: str | None = None
    channel: str | None = None
    preprocessing: dict | None = None
    segmentation_method: str | None = None
    segmentation: dict | None = None
    morphology: dict | None = None
    roi_method: str | None = None
    roi_config: dict | None = None
    software_version: str | None = None
    notes: str | None = None


@dataclass
class ProcessingResult:
    evaluation_id: str
    processing_configuration_id: str
    original_image_id: str
    mask_image_id: str
    fluorescent_pixels: int
    roi_pixels: int
    fr_percent: float
    id: str = field(default_factory=_new_id)
    processed_at: datetime | None = None
    overlay_image_id: str | None = None
    threshold_used: float | None = None
    processing_time_ms: float | None = None
    algorithm_notes: str | None = None


@dataclass
class ValidationReference:
    evaluation_id: str
    reference_type: str
    domain_description: str
    procedure_description: str
    id: str = field(default_factory=_new_id)
    created_at: datetime | None = None
    fr_reference_percent: float | None = None
    reference_mask_path: str | None = None
    notes: str | None = None


@dataclass
class AcquisitionMetadata:
    evaluation_id: str
    id: str = field(default_factory=_new_id)
    captured_at: datetime | None = None
    camera_model: str | None = None
    image_format: str | None = None
    distance_mm: float | None = None
    geometry_notes: str | None = None
    illumination_notes: str | None = None
    ambient_light_notes: str | None = None
    camera_settings: dict | None = None
    electrical_config_notes: str | None = None
    marker_application_notes: str | None = None
    removal_notes: str | None = None


@dataclass
class Report:
    evaluation_id: str
    file_path: str
    id: str = field(default_factory=_new_id)
    generated_at: datetime | None = None
    report_version: str | None = None
    notes: str | None = None


@dataclass
class DeviceConfiguration:
    device_name: str
    device_type: str
    enabled: bool
    id: str = field(default_factory=_new_id)
    created_at: datetime | None = None
    updated_at: datetime | None = None
    host: str | None = None
    capture_endpoint: str | None = None
    notes: str | None = None