"""Reportes PDF demostrativos del SMFR.

Los valores analíticos son ficticios hasta integrar el procesamiento real.
"""
from __future__ import annotations

from io import BytesIO
from urllib.parse import quote

from fastapi import APIRouter, HTTPException, Response
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

router = APIRouter(prefix="/reports", tags=["reports"])

TITLE = "Reporte de evaluación de fluorescencia residual en superficie"
PRIMARY = colors.HexColor("#1E293B")
SECONDARY = colors.HexColor("#0E7490")
ACCENT = colors.HexColor("#0284C7")
TEXT = colors.HexColor("#0F172A")
MUTED = colors.HexColor("#64748B")
BORDER = colors.HexColor("#E2E8F0")
SUBTLE = colors.HexColor("#F1F5F9")
INFO_BG = colors.HexColor("#F0F9FF")
WARNING_BG = colors.HexColor("#FFFBEB")
WARNING = colors.HexColor("#D97706")

DEMO_EVALUATIONS = {
    "EV-2026-0008": {"date": "18/09/2026 09:42", "establishment": "Hospital demostrativo", "area": "UCI", "location": "Box 03", "surface": "Baranda de cama", "operator": "Operador demo", "fr": 18.4, "config": "DEV-003"},
    "EV-2026-0007": {"date": "17/09/2026 15:18", "establishment": "Hospital demostrativo", "area": "Emergencias", "location": "Cubículo 02", "surface": "Mesa auxiliar", "operator": "Operador demo", "fr": 31.7, "config": "DEV-003"},
    "EV-2026-0006": {"date": "17/09/2026 11:06", "establishment": "Hospital demostrativo", "area": "Hospitalización", "location": "Habitación 12", "surface": "Manija", "operator": "Operador demo", "fr": 9.8, "config": "DEV-002"},
}


def _header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(PRIMARY)
    canvas.rect(0, height - 18*mm, width, 18*mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 12)
    canvas.drawString(18*mm, height - 11.5*mm, "SMFR")
    canvas.setFont("Helvetica", 7.5)
    canvas.drawRightString(width - 18*mm, height - 11.5*mm, "Sistema de Monitoreo de Fluorescencia Residual")
    canvas.setStrokeColor(BORDER)
    canvas.line(18*mm, 13*mm, width - 18*mm, 13*mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(18*mm, 8*mm, "Documento generado localmente por SMFR")
    canvas.drawRightString(width - 18*mm, 8*mm, f"Página {doc.page}")
    canvas.restoreState()


def _section(title: str, style) -> Table:
    t = Table([[Paragraph(title, style)]], colWidths=[174*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), SUBTLE),
        ("LINEBEFORE", (0,0), (0,-1), 3, SECONDARY),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    return t


def _build_demo_pdf(code: str, data: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
        topMargin=26*mm, bottomMargin=20*mm, title=TITLE, author="SMFR"
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=PRIMARY, spaceAfter=4)
    subtitle = ParagraphStyle("Subtitle", parent=styles["Normal"], fontSize=8.5, leading=12, textColor=MUTED, spaceAfter=10)
    section_style = ParagraphStyle("Section", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=PRIMARY)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=9, leading=13.5, textColor=TEXT)
    small = ParagraphStyle("Small", parent=body, fontSize=8, leading=11, textColor=MUTED)
    demo = ParagraphStyle("Demo", parent=body, fontName="Helvetica-Bold", fontSize=8.5, leading=12, textColor=colors.HexColor("#92400E"), alignment=TA_CENTER)
    metric_label = ParagraphStyle("MetricLabel", parent=small, alignment=TA_CENTER)
    metric_value = ParagraphStyle("MetricValue", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=24, leading=28, textColor=SECONDARY, alignment=TA_CENTER)

    story = [
        Paragraph(TITLE, title_style),
        Paragraph(f"Evaluación {code} · {data['date']}", subtitle),
    ]
    demo_box = Table([[Paragraph("MODO DEMOSTRACIÓN - El valor de FR de este documento es ficticio y se utiliza únicamente para verificar el flujo del software y el formato del reporte.", demo)]], colWidths=[174*mm])
    demo_box.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),WARNING_BG),("BOX",(0,0),(-1,-1),0.7,colors.HexColor("#FDE68A")),("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    story += [demo_box, Spacer(1, 5*mm), _section("1. Identificación de la evaluación", section_style), Spacer(1, 2.5*mm)]

    rows = [
        ["Código", code, "Fecha y hora", data["date"]],
        ["Establecimiento", data["establishment"], "Área / servicio", data["area"]],
        ["Ubicación", data["location"], "Superficie", data["surface"]],
        ["Operador", data["operator"], "Configuración", data["config"]],
    ]
    info = Table(rows, colWidths=[29*mm, 58*mm, 29*mm, 58*mm])
    info.setStyle(TableStyle([
        ("FONTNAME",(0,0),(-1,-1),"Helvetica"),("FONTNAME",(0,0),(0,-1),"Helvetica-Bold"),("FONTNAME",(2,0),(2,-1),"Helvetica-Bold"),
        ("FONTSIZE",(0,0),(-1,-1),8.3),("TEXTCOLOR",(0,0),(-1,-1),TEXT),("BACKGROUND",(0,0),(0,-1),SUBTLE),("BACKGROUND",(2,0),(2,-1),SUBTLE),
        ("GRID",(0,0),(-1,-1),0.4,BORDER),("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
    ]))
    story += [info, Spacer(1, 5*mm), _section("2. Resultado", section_style), Spacer(1, 3*mm)]

    metric = Table([
        [Paragraph("Fluorescencia residual (FR)", metric_label), Paragraph("Estado del resultado", metric_label), Paragraph("Versión de configuración", metric_label)],
        [Paragraph(f'{data["fr"]:.1f}%', metric_value), Paragraph("DEMOSTRATIVO", ParagraphStyle("State", parent=metric_value, fontSize=12, leading=16, textColor=WARNING)), Paragraph(data["config"], ParagraphStyle("Cfg", parent=metric_value, fontSize=13, leading=17, textColor=ACCENT))],
    ], colWidths=[58*mm,58*mm,58*mm])
    metric.setStyle(TableStyle([("BOX",(0,0),(-1,-1),0.6,BORDER),("INNERGRID",(0,0),(-1,-1),0.4,BORDER),("BACKGROUND",(0,0),(-1,0),SUBTLE),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    story += [metric, Spacer(1, 3*mm), Paragraph("El valor mostrado no proviene todavía del procesamiento de una imagen real. Cuando se integre el pipeline validado, esta sección incorporará los conteos de píxeles fluorescentes, píxeles de ROI y la configuración efectiva utilizada.", small), Spacer(1, 5*mm)]

    story += [_section("3. Evidencia de adquisición y procesamiento", section_style), Spacer(1, 3*mm)]
    evidence = Table([["Imagen original", "ROI", "Máscara binaria", "Superposición"],["Pendiente", "Pendiente", "Pendiente", "Pendiente"]], colWidths=[43.5*mm]*4, rowHeights=[9*mm,22*mm])
    evidence.setStyle(TableStyle([("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),8),("TEXTCOLOR",(0,0),(-1,0),PRIMARY),("TEXTCOLOR",(0,1),(-1,1),MUTED),("ALIGN",(0,0),(-1,-1),"CENTER"),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("BACKGROUND",(0,0),(-1,0),SUBTLE),("GRID",(0,0),(-1,-1),0.5,BORDER)]))
    story += [evidence, Spacer(1, 2*mm), Paragraph("Los espacios se mantienen explícitamente como pendientes para no fabricar evidencia visual antes de integrar la persistencia y el procesamiento real.", small), Spacer(1, 5*mm)]

    story += [_section("4. Interpretación y alcance", section_style), Spacer(1, 3*mm)]
    note = Table([[Paragraph("El prototipo evalúa cuantitativamente la remoción de un marcador fluorescente como indicador óptico indirecto del desempeño del procedimiento de limpieza de superficies. Su finalidad es complementar los procesos de monitoreo, auditoría y control asociados a la limpieza y desinfección hospitalaria, pero no determina directamente la eficacia microbiológica de la desinfección.", body)]], colWidths=[174*mm])
    note.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),INFO_BG),("BOX",(0,0),(-1,-1),0.6,colors.HexColor("#BFDBFE")),("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8)]))
    story += [note, Spacer(1, 5*mm), _section("5. Trazabilidad", section_style), Spacer(1, 3*mm)]
    trace = Table([["Evaluación", code],["Configuración mostrada", data["config"]],["Versión del reporte", "DEMO-2.0"],["Naturaleza del dato analítico", "Ficticio - demostración de software"]], colWidths=[55*mm,119*mm])
    trace.setStyle(TableStyle([("FONTNAME",(0,0),(0,-1),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),8.3),("BACKGROUND",(0,0),(0,-1),SUBTLE),("GRID",(0,0),(-1,-1),0.4,BORDER),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    story += [trace]

    doc.build(story, onFirstPage=_header_footer, onLaterPages=_header_footer)
    return buffer.getvalue()


@router.get("/demo")
def list_demo_reports() -> dict:
    return {"mode": "demo", "reports": [{"evaluation_code": code, "title": TITLE} for code in DEMO_EVALUATIONS]}


@router.get("/demo/{evaluation_code}/pdf")
def demo_report_pdf(evaluation_code: str) -> Response:
    data = DEMO_EVALUATIONS.get(evaluation_code)
    if data is None:
        raise HTTPException(status_code=404, detail="Evaluación demostrativa no encontrada")
    pdf = _build_demo_pdf(evaluation_code, data)
    filename = f"SMFR_{evaluation_code}_DEMO.pdf"
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={filename}; filename*=UTF-8''{quote(filename)}",
            "Content-Length": str(len(pdf)),
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
        },
    )
