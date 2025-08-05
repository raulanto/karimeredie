from io import BytesIO

from django.shortcuts import get_object_or_404
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib import colors
from django.http import HttpResponse
from reportlab.lib.units import inch
from django.utils import timezone
from servicios.models import Servicio



def generar_pdf_servicio(request, pk):
    servicio = get_object_or_404(Servicio, pk=pk, tecnico__user=request.user)

    # Crear buffer para el PDF
    buffer = BytesIO()

    # Crear el objeto PDF
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        alignment=1,  # Centrado
        spaceAfter=20
    )
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        alignment=1,
        spaceAfter=15
    )
    normal_style = styles['Normal']

    # Logo de la empresa (opcional)
    # logo_path = 'static/img/logo.png'
    # if os.path.exists(logo_path):
    #     p.drawImage(logo_path, 30, height-100, width=100, height=70)

    # Título
    p.setFont("Helvetica-Bold", 16)
    p.drawCentredString(width / 2, height - 50, "Reporte de Servicio")

    # Información de la empresa
    p.setFont("Helvetica", 10)
    p.drawString(30, height - 80, f"Empresa: {servicio.cliente.empresa}")
    p.drawString(30, height - 95, f"Dirección: {servicio.cliente.direccion_empresa}")
    p.drawString(30, height - 110,
                 f"Contacto: {servicio.cliente.encargado_nombre} - {servicio.cliente.encargado_telefono}")

    # Línea divisoria
    p.line(30, height - 120, width - 30, height - 120)

    # Detalles del servicio
    y_position = height - 150

    data = [
        ["Folio:", servicio.folio],
        ["Fecha de Solicitud:", servicio.fecha_solicitud.strftime("%d/%m/%Y")],
        ["Fecha Programada:", servicio.fecha_programada.strftime("%d/%m/%Y") if servicio.fecha_programada else "N/A"],
        ["Estado:", servicio.get_validacion_display()],
        ["Técnico:", f"{servicio.tecnico.nombre} ({servicio.tecnico.telefono})"],
        ["Equipo:", f"{servicio.equipo.nombre} - {servicio.equipo.marca} {servicio.equipo.modelo}"],
        ["Serie:", servicio.equipo.serie],
    ]

    if servicio.fecha_reprogramacion:
        data.append(["Fecha Reprogramada:", servicio.fecha_reprogramacion.strftime("%d/%m/%Y")])
    if servicio.fecha_terminacion:
        data.append(["Fecha de Terminación:", servicio.fecha_terminacion.strftime("%d/%m/%Y")])

    # Crear tabla
    t = Table(data, colWidths=[2 * inch, 4 * inch])
    t.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
    ]))

    t.wrapOn(p, width - 60, height)
    t.drawOn(p, 30, y_position - len(data) * 20)

    # Descripción del servicio
    y_position -= len(data) * 20 + 30

    p.setFont("Helvetica-Bold", 12)
    p.drawString(30, y_position, "Detalles del Servicio:")
    p.setFont("Helvetica", 10)

    requerimientos = servicio.requerimientos_especiales or "No especificado"
    refacciones = servicio.refacciones or "No especificado"
    referencias = servicio.equipo.referencias or "No especificado"

    p.drawString(30, y_position - 20, f"Requerimientos: {requerimientos}")
    p.drawString(30, y_position - 40, f"Refacciones: {refacciones}")
    p.drawString(30, y_position - 60, f"Referencias: {referencias}")

    # Documentos adjuntos (si existen)
    if servicio.documentos.exists():
        y_position -= 90
        p.setFont("Helvetica-Bold", 12)
        p.drawString(30, y_position, "Documentos Adjuntos:")
        p.setFont("Helvetica", 10)

        for i, doc in enumerate(servicio.documentos.all()):
            p.drawString(30, y_position - 20 - (i * 15), f"- {doc.nombre} ({doc.fecha_carga.strftime('%d/%m/%Y')})")


    # MArca de agua rpa
    p.setFont("Helvetica-Oblique", 40)
    p.setFillColor(colors.lightgrey)
    p.drawCentredString(width / 2, height / 2, "RPA - Servicio Técnico")
    # Pie de página
    p.setFont("Helvetica", 8)
    p.drawCentredString(width / 2, 30, f"Generado el {timezone.now().strftime('%d/%m/%Y %H:%M')}")

    # Finalizar el PDF
    p.showPage()
    p.save()

    # Obtener el PDF y devolverlo como respuesta
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="servicio_{servicio.folio}.pdf"'
    return response