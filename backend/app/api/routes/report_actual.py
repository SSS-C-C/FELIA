"""PDF descargable de una comparación real actual o guardada."""
import base64
import binascii
from html import escape
from io import BytesIO

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont, TTFError
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether

router = APIRouter(prefix="/reports", tags=["reports"])

# Tipografía legible, incorporada al PDF sin distribuir archivos de fuentes.
_FONT_ROOT = "/usr/share/fonts/truetype/dejavu/"
try:
    pdfmetrics.registerFont(TTFont("FeliaBody", _FONT_ROOT + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("FeliaBold", _FONT_ROOT + "DejaVuSans-Bold.ttf"))
    FONT_BODY, FONT_BOLD = "FeliaBody", "FeliaBold"
except (OSError, ValueError, TTFError):
    FONT_BODY, FONT_BOLD = "Helvetica", "Helvetica-Bold"


class ImageResult(BaseModel):
    fr_percent: float = Field(ge=0, le=100)
    fluorescent_pixels: int = Field(ge=0)
    original: str
    mask_png: str
    overlay_png: str

class ReportRequest(BaseModel):
    establishment: str = Field(max_length=200)
    area: str = Field(max_length=200)
    location: str = Field(max_length=200)
    surface: str = Field(max_length=200)
    operator: str = Field(max_length=200)
    notes: str = Field(default="", max_length=1000)
    before: ImageResult
    after: ImageResult
    roi_pixels: int = Field(gt=0)
    threshold_used: int = Field(ge=0, le=255)
    reduction_percent: float | None = None
    color_space: str = Field(max_length=30)
    channel: int | None = None
    roi_method: str = Field(max_length=30)
    marker_color: str | None = None


def picture(encoded: str, max_w=50*mm, max_h=48*mm):
    raw = encoded.split(',', 1)[-1]
    if len(raw) > 10_000_000:
        raise HTTPException(413, "Imagen demasiado grande para el reporte")
    try:
        blob = base64.b64decode(raw, validate=True)
        if len(blob) > 7_500_000:
            raise ValueError('Imagen demasiado grande')
        img = Image(BytesIO(blob))
        scale = min(max_w / img.imageWidth, max_h / img.imageHeight)
        img.drawWidth = img.imageWidth * scale
        img.drawHeight = img.imageHeight * scale
        return img
    except (ValueError, binascii.Error, TypeError, OSError) as exc:
        raise HTTPException(422, f"Imagen del reporte inválida: {exc}") from exc


def interpretation(before_pixels: int, after_pixels: int, reduction_percent: float | None, before_fr: float, after_fr: float) -> str:
    difference = before_fr - after_fr
    base = f"Fluorescencia detectada ANTES: {before_fr:.3f} %. DESPUÉS: {after_fr:.3f} %. Diferencia absoluta: {difference:+.3f} puntos porcentuales. "
    if before_pixels == 0:
        return base + "Sin fluorescencia inicial detectable, la reducción relativa no es calculable. Revisa la aplicación del marcador y las condiciones de captura."
    if reduction_percent is not None and reduction_percent < 0:
        return base + "La fluorescencia residual DESPUÉS es mayor que la inicial. Revisa las zonas detectadas, el encuadre y la iluminación antes de repetir la evaluación."
    if after_pixels == 0:
        return base + "DESPUÉS no se detectó fluorescencia residual con el método actual. Revisa la máscara para confirmar que la ausencia de señal no se deba a condiciones de captura o segmentación."
    return base + "DESPUÉS permanece fluorescencia residual detectable. Revisa las zonas resaltadas y considera repetir la limpieza donde persista el marcador."


@router.post('/current/pdf')
def current_report_pdf(data: ReportRequest) -> Response:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=21*mm, rightMargin=21*mm,
                            topMargin=23*mm, bottomMargin=23*mm, title='FELIA | Informe de evaluación de fluorescencia residual')
    styles = getSampleStyleSheet()
    normal = styles['BodyText']
    small = ParagraphStyle('FELIAsmall', parent=normal, fontName=FONT_BODY, fontSize=8.5, leading=13, textColor=colors.HexColor('#30293D'))
    heading = ParagraphStyle('FELIAheading', parent=styles['Heading2'], fontName=FONT_BOLD, fontSize=10.5, leading=15, spaceBefore=10, spaceAfter=7, textColor=colors.HexColor('#633A8F'))
    subtitle = ParagraphStyle('FELIAsubtitle', parent=normal, fontName=FONT_BODY, fontSize=11.5, leading=18, alignment=TA_CENTER, textColor=colors.HexColor('#49395c'))
    def p(value: str):
        return Paragraph(escape(str(value)).replace('\n', '<br/>'), small)
    brand = ParagraphStyle('FELIAbrand', parent=styles['Title'], fontName=FONT_BOLD, fontSize=28, leading=36, textColor=colors.HexColor('#553280'), alignment=TA_CENTER, spaceAfter=6)

    reduction = 'No calculable' if data.reduction_percent is None else f'{data.reduction_percent:.2f} %'
    interp = interpretation(data.before.fluorescent_pixels, data.after.fluorescent_pixels, data.reduction_percent, data.before.fr_percent, data.after.fr_percent)

    story = [
        Paragraph('FELIA', brand),
        Paragraph('Informe de evaluación de fluorescencia residual', subtitle),
        Spacer(1, 8*mm),
        Paragraph('1. Información de la evaluación', heading)
    ]
    metadata = [('Establecimiento', data.establishment), ('Área / servicio', data.area),
                ('Ubicación', data.location), ('Superficie', data.surface),
                ('Responsable', data.operator), ('Observaciones', data.notes or '—')]
    t = Table([[p(k), p(v)] for k,v in metadata], colWidths=[42*mm, 126*mm], hAlign='LEFT')
    t.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#e6dff0')),
                           ('BACKGROUND',(0,0),(0,-1),colors.HexColor('#f1f5f9')),
                           ('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story += [t, Spacer(1, 5*mm), Paragraph('2. Resultados', heading)]
    results = Table([[p('ANTES'),p('DESPUÉS'),p('Reducción de fluorescencia')],
                     [p(f'{data.before.fr_percent:.3f} %'),p(f'{data.after.fr_percent:.3f} %'),p(reduction)]], colWidths=[56*mm,56*mm,56*mm])
    results.setStyle(TableStyle([('BOX',(0,0),(-1,-1),.5,colors.HexColor('#dcd0ee')),
                                 ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#efe7fb')),
                                 ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8)]))
    story += [results, Spacer(1, 3*mm), p(f'ROI: {data.roi_pixels} píxeles | Umbral común: {data.threshold_used} | Espacio: {data.color_space} | Canal: {data.channel if data.channel is not None else "No aplica"} | Método ROI: {data.roi_method} | Gel: {data.marker_color or "No registrado"}'),
              Spacer(1, 4*mm), Paragraph('Interpretación y recomendación', heading), p(interp), Spacer(1, 5*mm), Paragraph('3. Evidencia visual', heading)]
    for label, result in [('ANTES',data.before),('DESPUÉS',data.after)]:
        pics = [picture(result.original),picture(result.mask_png),picture(result.overlay_png)]
        panel = Table([[p('Original'),p('Máscara'),p('Zonas detectadas')], pics], colWidths=[56*mm,56*mm,56*mm])
        panel.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ALIGN',(0,0),(-1,-1),'CENTER'),
                                   ('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#e6dff0')),
                                   ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        story.append(KeepTogether([Paragraph(label, heading),panel,Spacer(1,4*mm)]))
    story += [Spacer(1, 3*mm), p('FELIA · Evaluación de fluorescencia residual.')]

    def branded_footer(canvas, document):
        canvas.saveState()
        w, _ = A4
        canvas.setStrokeColor(colors.HexColor('#d8c7e9'))
        canvas.line(21*mm, 17*mm, w-21*mm, 17*mm)
        canvas.setFont(FONT_BODY, 7)
        canvas.setFillColor(colors.HexColor('#81728d'))
        canvas.drawString(21*mm, 12*mm, 'FELIA  |  Desarrollado por: Sarah Chavez')
        canvas.drawRightString(w-21*mm, 12*mm, f'Página {document.page}')
        canvas.restoreState()

    doc.build(story, onFirstPage=branded_footer, onLaterPages=branded_footer)
    pdf = buf.getvalue()
    return Response(content=pdf, media_type='application/pdf', headers={
        'Content-Disposition': 'attachment; filename="FELIA_evaluacion.pdf"',
        'Cache-Control':'no-store', 'Content-Length':str(len(pdf))})
