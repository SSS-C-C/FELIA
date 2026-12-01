class SmfrError(Exception):
    pass


class ValidationError(SmfrError):
    pass


class PersistenceError(SmfrError):
    pass


class ImageReadError(SmfrError):
    pass


class CameraConnectionError(SmfrError):
    pass


class CameraCaptureError(SmfrError):
    pass


class ProcessingError(SmfrError):
    pass


class ReportGenerationError(SmfrError):
    pass


class NotFoundError(PersistenceError):
    pass


class EvaluationNotFoundError(NotFoundError):
    pass


class ImageNotFoundError(NotFoundError):
    pass


class FrozenConfigurationError(ValidationError):
    pass


class ImmutableImageError(ValidationError):
    pass


class SingleResultPerEvaluationError(ValidationError):
    pass


class InvalidStatusTransitionError(ValidationError):
    pass


class EvaluationCodeAlreadyExistsError(ValidationError):
    pass


class ConfigurationVersionAlreadyExistsError(ValidationError):
    pass