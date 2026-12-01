"""Etapa OUTPUTS: contenedor de resultados del pipeline (ETAPA 3).

``ProcessingOutput`` transporta TODO el resultado del pipeline en memoria.

Decisiones aprobadas:
- ETAPA 3 NO persiste máscaras ni overlays en disco (no se crean
  ``ImageAsset`` derivadas). ``ProcessingOutput`` NO contiene
  ``mask_path`` / ``overlay_path``; las matrices viven en memoria.
- Se separa de ``ProcessingResult`` (entidad persistida): la conversión de
  ``ProcessingOutput`` a ``ProcessingResult`` y la escritura en repositorios
  ocurrirán en la etapa de integración (ETAPA 4), no aquí.
- ``processing_time_ms`` se informa pero NUNCA se usa para comparar
  determinismo: la determinismo se expresa sobre máscara, contadores,
  FR y threshold (ver tests).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

__all__ = ["ProcessingOutput"]


@dataclass
class ProcessingOutput:
    fluorescent_pixels: int
    roi_pixels: int
    fr_percent: float
    threshold_used: float | None
    processing_time_ms: float
    mask: np.ndarray  # máscara booleana en memoria (True = fluorescente)
    roi_mask: np.ndarray  # máscara de la ROI en memoria (True = en ROI)
    overlay: np.ndarray | None = None  # overlay en memoria (opcional, None por defecto)
    algorithm_notes: list[str] = field(default_factory=list)