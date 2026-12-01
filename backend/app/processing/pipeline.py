"""Pipeline de procesamiento de fluorescencia (ETAPA 3).

Orquesta las etapas en el siguiente orden (todas deterministas):

    1. Preprocess   (solo NO_OP en ETAPA 3; sin inventar blur/kernel)
    2. Color        (espacio de color destino EXPLÍCITO; sin asumir HSV/S)
    3. Channel      (selección de canal EXPLÍCITA si hace falta)
    4. ROI          (región explícita; WHOLE_IMAGE debe elegirse; vacía→error)
    5. Segment      (OTSU candidato -> threshold numérico; MASK_INPUT -> None)
    6. Morphology   (NONE por defecto; solo si se configuró explícitamente)
    7. Measure      (cuenta SOLO dentro de la ROI; FR = fluorescente/ROI*100)

Salida: ``ProcessingOutput`` 100% en memoria. NO escribe archivos, NO crea
``ImageAsset`` derivadas y NO contacta cámaras ni ESP32. La persistencia de
un ``ProcessingResult`` es responsabilidad de una etapa posterior (integración).

Determinismo: las etapas anteriores devuelven los mismos valores para la
misma entrada+config. ``processing_time_ms`` se mide para diagnóstico y NO
participa en ninguna comparación de determinismo.
"""

from __future__ import annotations

import time

import numpy as np

from app.processing.errors import ImageSourceNotProvidedError
from app.processing.outputs import ProcessingOutput
from app.processing.params import ProcessingParams
from app.processing.stages.channel import select_channel
from app.processing.stages.color import transform_color_space
from app.processing.stages.measure import measure_fluorescent
from app.processing.stages.morphology import apply_morphology
from app.processing.stages.preprocessing import apply_preprocessing
from app.processing.stages.roi import build_roi_mask
from app.processing.stages.segmentation import segment

__all__ = ["ProcessingPipeline", "run_pipeline"]


class ProcessingPipeline:
    """Pipeline determinista de ETAPA 3 (sin I/O externa en esta etapa)."""

    def run(
        self,
        image: np.ndarray,
        params: ProcessingParams,
        classification_mask: np.ndarray | None = None,
    ) -> ProcessingOutput:
        """Ejecuta el pipeline completo sobre una imagen (todos en memoria).

        Parámetros
        ----------
        image : np.ndarray
            Imagen de entrada (origen desconocido para el pipeline: archivo,
            cámara ESP32 o sintética; el pipeline no depende del origen).
        params : ProcessingParams
            Parámetros explícitos (ROI, segmentación, color, morfología...).
        classification_mask : np.ndarray | None
            Solo para ``MASK_INPUT``: máscara de entrada (bool o 0/1).

        Devuelve
        --------
        ProcessingOutput (en memoria; sin paths; sin persistencia).
        """
        return _run(
            image=image,
            params=params,
            classification_mask=classification_mask,
        )


def run_pipeline(
    image: np.ndarray,
    params: ProcessingParams,
    classification_mask: np.ndarray | None = None,
) -> ProcessingOutput:
    """Función de conveniencia: pipeline de una sola corrida."""
    return ProcessingPipeline().run(
        image=image,
        params=params,
        classification_mask=classification_mask,
    )


def _run(
    image: np.ndarray,
    params: ProcessingParams,
    classification_mask: np.ndarray | None,
) -> ProcessingOutput:
    if image is None:
        raise ImageSourceNotProvidedError(
            "El pipeline necesita una imagen (ndarray); no se proveyó ninguna."
        )
    params.validate()

    started = time.perf_counter()
    notes: list[str] = []

    # --- 1. Preprocesamiento (solo NO_OP en ETAPA 3) -------------------------
    working = apply_preprocessing(image, params.preprocessing)
    if params.preprocessing:
        notes.append(f"preprocessing={params.preprocessing!r}")

    # --- 2. Color (espacio explícito, sin asumir HSV) ------------------------
    working = transform_color_space(
        working,
        params.color_space,
        params.source_color_space,
    )
    notes.append(f"color={params.color_space!r}")

    # --- 3. Canal (explícito; solo si tras color sigue multicanal) -----------
    if working.ndim == 3:
        working = select_channel(working, params.channel)
        notes.append(f"channel={params.channel!r}")
    else:
        # GRAY 2D: sin canales que elegir. Si se declaró un channel, se
        # valida que sea consistente (None).
        if params.channel is not None:
            select_channel(working, None)  # lanza error si es incoherente
        notes.append("channel=mono")

    # --- 4. ROI (explícita; vacía → error) -----------------------------------
    roi_mask = build_roi_mask(
        working.shape[0],
        working.shape[1],
        params.roi_method,
        params.roi_config,
    )
    notes.append(f"roi={params.roi_method!r}")

    # --- 5. Segmentación -----------------------------------------------------
    mask_bool, threshold_used = segment(
        working,
        params.segmentation_method,
        classification_mask,
    )
    notes.append(
        f"segmentation={params.segmentation_method!r} "
        f"(threshold_used={threshold_used!r})"
    )

    # --- 6. Morfología (NONE salvo configuración explícita) ------------------
    mask_bool = apply_morphology(mask_bool, params.morphology)
    if params.morphology:
        notes.append(f"morphology={params.morphology!r}")

    # --- 7. Medición (solo dentro de la ROI) ---------------------------------
    measured = measure_fluorescent(mask_bool, roi_mask)

    elapsed_ms = (time.perf_counter() - started) * 1000.0

    return ProcessingOutput(
        fluorescent_pixels=int(measured["fluorescent_pixels"]),
        roi_pixels=int(measured["roi_pixels"]),
        fr_percent=float(measured["fr_percent"]),
        threshold_used=threshold_used,
        processing_time_ms=elapsed_ms,
        mask=mask_bool,
        roi_mask=roi_mask,
        overlay=None,
        algorithm_notes=notes,
    )