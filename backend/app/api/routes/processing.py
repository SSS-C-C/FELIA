"""API de ensayo óptico: sin persistencia y sin interpretación microbiológica."""
import base64
import binascii

import cv2
import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.processing.params import ProcessingParams
from app.processing.pipeline import run_pipeline

router = APIRouter(prefix="/processing", tags=["processing"])


class ProcessRequest(BaseModel):
    image_base64: str
    color_space: str  # GRAY o RGB; elección explícita del operador
    channel: int | None = None
    roi_method: str  # WHOLE_IMAGE o CIRCLE
    roi_config: dict | None = None
    segmentation_method: str = Field(pattern="^OTSU$")


def png_data_url(image: np.ndarray) -> str:
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        raise HTTPException(500, "No se pudo codificar la visualización")
    return "data:image/png;base64," + base64.b64encode(encoded.tobytes()).decode("ascii")


@router.post("/preview")
def preview(req: ProcessRequest) -> dict:
    try:
        raw = base64.b64decode(req.image_base64, validate=True)
    except (ValueError, binascii.Error):
        raise HTTPException(422, "La imagen no está codificada correctamente en base64")
    if not raw or len(raw) > 12 * 1024 * 1024:
        raise HTTPException(413, "Imagen vacía o demasiado grande (máximo 12 MB)")
    image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(422, "No se pudo decodificar la imagen")
    if req.color_space not in {"GRAY", "RGB"}:
        raise HTTPException(422, "Selecciona explícitamente GRAY o RGB")
    if req.roi_method not in {"WHOLE_IMAGE", "CIRCLE", "RECTANGLE"}:
        raise HTTPException(422, "Selecciona WHOLE_IMAGE, CIRCLE o RECTANGLE")
    if req.color_space == "GRAY" and req.channel is not None:
        raise HTTPException(422, "GRAY no admite canal")
    if req.color_space == "RGB" and req.channel not in (0, 1, 2):
        raise HTTPException(422, "RGB requiere un canal: 0=rojo, 1=verde, 2=azul")
    try:
        result = run_pipeline(image, ProcessingParams(
            roi_method=req.roi_method,
            roi_config=req.roi_config,
            segmentation_method=req.segmentation_method,
            color_space=req.color_space,
            source_color_space="BGR",  # cv2.imdecode devuelve BGR
            channel=req.channel,
            preprocessing="NO_OP",
            morphology=None,
        ))
    except (ValueError, TypeError) as exc:
        raise HTTPException(422, str(exc)) from exc

    valid_fluorescence = result.mask & result.roi_mask
    mask = np.zeros(image.shape[:2], dtype=np.uint8)
    mask[valid_fluorescence] = 255
    overlay = image.copy()
    # Magenta es color de visualización, no clasificación espectral.
    overlay[valid_fluorescence] = (overlay[valid_fluorescence].astype(np.float32) * 0.45 +
                                   np.array([255, 0, 255], dtype=np.float32) * 0.55).astype(np.uint8)
    return {
        "fr_percent": result.fr_percent,
        "fluorescent_pixels": result.fluorescent_pixels,
        "roi_pixels": result.roi_pixels,
        "threshold_used": result.threshold_used,
        "processing_time_ms": result.processing_time_ms,
        "width": int(image.shape[1]), "height": int(image.shape[0]),
        "mask_png": png_data_url(mask),
        "overlay_png": png_data_url(overlay),
        "notes": result.algorithm_notes,
        "experimental": True,
    }

class PairRequest(BaseModel):
    before_base64: str
    after_base64: str
    roi_method: str
    roi_config: dict | None = None
    color_space: str = "GRAY"
    channel: int | None = None
    marker_color: str | None = None
    normalize_resolution: bool = True


def _decode_pair_image(encoded: str) -> np.ndarray:
    try:
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise HTTPException(422, "Imagen base64 inválida") from exc
    if not raw or len(raw) > 12 * 1024 * 1024:
        raise HTTPException(413, "Imagen vacía o demasiado grande (12 MB máximo)")
    img = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(422, "Imagen JPEG inválida")
    return img


@router.post("/compare")
def compare(req: PairRequest) -> dict:
    """Comparación exploratoria pareada: mismo canal, ROI y umbral Otsu inicial."""
    from app.processing.stages.roi import build_roi_mask

    before = _decode_pair_image(req.before_base64)
    after = _decode_pair_image(req.after_base64)
    original_sizes = {"before": {"width": int(before.shape[1]), "height": int(before.shape[0])},
                      "after": {"width": int(after.shape[1]), "height": int(after.shape[0])}}
    normalized = False
    aspect_changed = False
    valid_after = np.ones(before.shape[:2], dtype=bool)
    if before.shape != after.shape:
        if not req.normalize_resolution:
            raise HTTPException(422, "Las fotografías tienen tamaños distintos. Habilita la preparación automática.")
        # Contain/letterbox: conserva todos los píxeles de la fotografía DESPUÉS
        # y nunca altera su relación de aspecto ni recorta gel del encuadre.
        target_h, target_w = before.shape[:2]
        source_h, source_w = after.shape[:2]
        scale = min(target_w / source_w, target_h / source_h)
        scaled_w = min(target_w, max(1, round(source_w * scale)))
        scaled_h = min(target_h, max(1, round(source_h * scale)))
        interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
        resized = cv2.resize(after, (scaled_w, scaled_h), interpolation=interpolation)
        x0, y0 = (target_w - scaled_w) // 2, (target_h - scaled_h) // 2
        after = np.zeros_like(before)
        after[y0:y0+scaled_h, x0:x0+scaled_w] = resized
        valid_after = np.zeros((target_h, target_w), dtype=bool)
        valid_after[y0:y0+scaled_h, x0:x0+scaled_w] = True
        normalized = True
        aspect_changed = abs(source_w / source_h - target_w / target_h) / (target_w / target_h) > 0.02
    else:
        x0 = y0 = 0
        scaled_w, scaled_h = before.shape[1], before.shape[0]
    if req.marker_color not in (None, "green", "orange"):
        raise HTTPException(422, "El gel debe ser verde o naranja")
    # Selección automática de canal según el gel, sin umbrales manuales.
    # Este método colorimétrico es experimental, pendiente de validación.
    if req.marker_color:
        rgb_before = cv2.cvtColor(before, cv2.COLOR_BGR2RGB)
        rgb_after = cv2.cvtColor(after, cv2.COLOR_BGR2RGB)
        if req.marker_color == "green":
            a = rgb_before[:, :, 1]
            b = rgb_after[:, :, 1]
            effective_channel = 1
        else:
            a = rgb_before[:, :, 0]
            b = rgb_after[:, :, 0]
            effective_channel = 0
        effective_space = "RGB"
    elif req.color_space == "GRAY" and req.channel is None:
        a = cv2.cvtColor(before, cv2.COLOR_BGR2GRAY)
        b = cv2.cvtColor(after, cv2.COLOR_BGR2GRAY)
        effective_space, effective_channel = "GRAY", None
    elif req.color_space == "RGB" and req.channel in (0, 1, 2):
        a = cv2.cvtColor(before, cv2.COLOR_BGR2RGB)[:, :, req.channel]
        b = cv2.cvtColor(after, cv2.COLOR_BGR2RGB)[:, :, req.channel]
        effective_space, effective_channel = "RGB", req.channel
    else:
        raise HTTPException(422, "Configuración de canal inválida")
    try:
        roi = build_roi_mask(a.shape[0], a.shape[1], req.roi_method, req.roi_config)
    except Exception as exc:
        raise HTTPException(422, str(exc)) from exc
    # Solo comparar píxeles presentes en AMBAS fotografías; excluir los bordes
    # añadidos al ajustar proporciones diferentes, sin contarlos como gel ausente.
    roi = roi & valid_after
    if not roi.any():
        raise HTTPException(422, "No hay región común válida entre las fotografías")
    # Máscara cromática experimental: el blanco/gris suele tener saturación baja.
    # Rangos HSV OpenCV (H 0..179, S 0..255), sujetos a validación con gel real.
    # Se aplica la MISMA configuración de color a ANTES y DESPUÉS.
    color_masks = None
    if req.marker_color:
        hsv_before = cv2.cvtColor(before, cv2.COLOR_BGR2HSV)
        hsv_after = cv2.cvtColor(after, cv2.COLOR_BGR2HSV)
        if req.marker_color == "green":
            hue_low, hue_high, sat_min = 35, 90, 65
        else:
            hue_low, hue_high, sat_min = 5, 28, 65
        color_masks = [
            (hsv[:, :, 0] >= hue_low) & (hsv[:, :, 0] <= hue_high)
            & (hsv[:, :, 1] >= sat_min) & roi
            for hsv in (hsv_before, hsv_after)
        ]
    # Otsu sobre los píxeles válidos de la imagen ANTES; el umbral queda fijo
    # para DESPUÉS, evitando dos umbrales adaptativos incomparables.
    threshold, _ = cv2.threshold(a[roi].reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    masks = [(x > threshold) & roi for x in (a, b)]
    if color_masks is not None:
        masks = [intensity_mask & chromatic_mask for intensity_mask, chromatic_mask in zip(masks, color_masks)]
    roi_pixels = int(roi.sum())
    counts = [int(m.sum()) for m in masks]
    fr = [100.0 * count / roi_pixels for count in counts]

    def view(image: np.ndarray, mask: np.ndarray) -> dict:
        overlay = image.copy()
        overlay[mask] = (overlay[mask].astype(np.float32) * .45 +
                         np.array([255, 0, 255], dtype=np.float32) * .55).astype(np.uint8)
        return {"mask_png": png_data_url((mask.astype(np.uint8) * 255)),
                "overlay_png": png_data_url(overlay)}

    return {
        "before": {"fr_percent": fr[0], "fluorescent_pixels": counts[0], **view(before, masks[0])},
        "after": {"fr_percent": fr[1], "fluorescent_pixels": counts[1], **view(after, masks[1])},
        "roi_pixels": roi_pixels,
        "threshold_used": float(threshold),
        "image_preparation": {"original_sizes": original_sizes, "analysis_size": {"width": int(before.shape[1]), "height": int(before.shape[0])}, "after_resized": normalized, "method": ("contain_with_padding_common_roi" if aspect_changed else "resize_after_to_before_without_crop") if normalized else "none", "aspect_ratio_changed": aspect_changed, "common_roi_percent": 100.0 * roi_pixels / roi.size, "after_position": {"x": x0, "y": y0, "width": scaled_w, "height": scaled_h}},
        "configuration_used": {"color_space": effective_space, "channel": effective_channel, "marker_color": req.marker_color, "color_filter": ({"space": "HSV", "hue_min": hue_low, "hue_max": hue_high, "saturation_min": sat_min, "experimental": True} if color_masks is not None else None), "roi_method": req.roi_method, "roi_config": req.roi_config},
        "reduction_percent": (100.0 * (counts[0] - counts[1]) / counts[0]) if counts[0] else None,
        "warning": ("Las fotografías tienen diferentes proporciones: DESPUÉS se ajustó sin deformar ni recortar, y se excluyeron los márgenes añadidos de la ROI. El cálculo es exploratorio y NO está validado para afirmar una reducción representativa si cambió el encuadre. Verifica visualmente ambas imágenes y, si la superficie no coincide, repite la captura. " if aspect_changed else "La imagen DESPUÉS se redimensionó para igualar su resolución con ANTES, sin recortar. El operador debe verificar que la superficie y el encuadre sean comparables; redimensionar no corrige desplazamientos ni perspectiva. " if normalized else "") + "Indicador óptico experimental: la máscara de tonalidad/saturación combinada con Otsu busca excluir blancos, pero puede incluir fondos coloreados o excluir fluorescencia tenue. No demuestra desinfección microbiológica; requiere validación con imágenes de referencia.",
        "experimental": True,
    }
