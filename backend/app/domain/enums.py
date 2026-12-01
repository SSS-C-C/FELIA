from enum import Enum


class EvaluationPhase(str, Enum):
    DEVELOPMENT = "DEVELOPMENT"
    TECHNICAL_VALIDATION = "TECHNICAL_VALIDATION"
    FUNCTIONAL_DEMONSTRATION = "FUNCTIONAL_DEMONSTRATION"


class EvaluationStatus(str, Enum):
    DRAFT = "DRAFT"
    IMAGE_ACQUIRED = "IMAGE_ACQUIRED"
    PROCESSED = "PROCESSED"
    SAVED = "SAVED"
    REPORT_GENERATED = "REPORT_GENERATED"


class AcquisitionSource(str, Enum):
    ESP32_CAM = "ESP32_CAM"
    FILE_UPLOAD = "FILE_UPLOAD"


class ImageKind(str, Enum):
    ORIGINAL = "ORIGINAL"
    MASK = "MASK"
    OVERLAY = "OVERLAY"
    ROI_PREVIEW = "ROI_PREVIEW"


class ProcessingConfigurationStatus(str, Enum):
    DEVELOPMENT = "DEVELOPMENT"
    FROZEN_FOR_VALIDATION = "FROZEN_FOR_VALIDATION"
    RETIRED = "RETIRED"


class FunctionalStage(str, Enum):
    BEFORE_REMOVAL = "BEFORE_REMOVAL"
    AFTER_REMOVAL = "AFTER_REMOVAL"