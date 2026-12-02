"""Generador de PDF profesional del Documento de Evidencias (Tarea Final Curso 2)."""

from __future__ import annotations

import os
import re
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    HRFlowable,
    Image as RLImage,
)
from PIL import Image as PILImage
from reportlab.pdfgen import canvas

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_MD = RAIZ / "EVIDENCIAS.md"
ARCHIVO_PDF = RAIZ / "EVIDENCIAS.pdf"


class NumeradorCanvas(canvas.Canvas):
    """Canvas que numera páginas en formato 'Página X de Y'."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_paginas = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_footer(num_paginas)
            super().showPage()
        super().save()

    def draw_footer(self, total_paginas: int):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#6B7280"))
        
        # Línea divisoria de pie de página
        self.setStrokeColor(colors.HexColor("#E5E7EB"))
        self.setLineWidth(0.5)
        self.line(40, 36, letter[0] - 40, 36)
        
        texto_izq = "Productora de Eventos A2A — Documento de Evidencias Oficial (Pauta Curso 2)"
        texto_der = f"Página {self._pageNumber} de {total_paginas}"
        self.drawString(40, 24, texto_izq)
        self.drawRightString(letter[0] - 40, 24, texto_der)
        self.restoreState()


def formatear_texto_md(texto: str) -> str:
    """Convierte marcas básicas de Markdown a etiquetas compatibles con ReportLab Paragraph."""
    t = texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # Restaurar tags permitidos
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    t = re.sub(r"`(.+?)`", r'<font face="Courier" color="#1E3A8A"><b>\1</b></font>', t)
    return t


def construir_pdf():
    doc = SimpleDocTemplate(
        str(ARCHIVO_PDF),
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=45,
        bottomMargin=50,
    )

    estilos = getSampleStyleSheet()

    estilo_titulo = ParagraphStyle(
        "DocTitulo",
        parent=estilos["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1E3A8A"),
        spaceAfter=6,
    )

    estilo_subtitulo = ParagraphStyle(
        "DocSubtitulo",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#374151"),
        spaceAfter=12,
    )

    estilo_h2 = ParagraphStyle(
        "DocH2",
        parent=estilos["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True,
    )

    estilo_h3 = ParagraphStyle(
        "DocH3",
        parent=estilos["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#0D9488"),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )

    estilo_h4 = ParagraphStyle(
        "DocH4",
        parent=estilos["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#1F2937"),
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True,
    )

    estilo_cuerpo = ParagraphStyle(
        "DocCuerpo",
        parent=estilos["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4,
    )

    estilo_cita = ParagraphStyle(
        "DocCita",
        parent=estilos["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#4B5563"),
        leftIndent=12,
        spaceBefore=2,
        spaceAfter=4,
    )

    estilo_codigo = ParagraphStyle(
        "DocCodigo",
        parent=estilos["Normal"],
        fontName="Courier",
        fontSize=7.2,
        leading=9.5,
        textColor=colors.HexColor("#1F2937"),
    )

    estilo_tabla_encabezado = ParagraphStyle(
        "TablaHead",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.white,
    )

    estilo_tabla_celda = ParagraphStyle(
        "TablaCell",
        fontName="Helvetica",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1F2937"),
    )

    elementos = []

    contenido = ARCHIVO_MD.read_text(encoding="utf-8")
    lineas = contenido.splitlines()

    i = 0
    en_codigo = False
    bloque_codigo = []

    while i < len(lineas):
        linea = lineas[i]

        # Bloques de código ```
        if linea.strip().startswith("```"):
            if en_codigo:
                # Cerrar bloque
                texto_bloque = "\n".join(bloque_codigo)
                # Escapar html
                texto_html = (
                    texto_bloque.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                    .replace("\n", "<br/>")
                    .replace(" ", "&nbsp;")
                )
                p_cod = Paragraph(texto_html, estilo_codigo)
                ancho_tabla = letter[0] - 80
                t_cod = Table([[p_cod]], colWidths=[ancho_tabla])
                t_cod.setStyle(
                    TableStyle([
                        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("PADDING", (0, 0), (-1, -1), 6),
                    ])
                )
                elementos.append(Spacer(1, 3))
                elementos.append(t_cod)
                elementos.append(Spacer(1, 5))
                bloque_codigo = []
                en_codigo = False
            else:
                en_codigo = True
                bloque_codigo = []
            i += 1
            continue

        if en_codigo:
            bloque_codigo.append(linea)
            i += 1
            continue

        linea_str = linea.strip()

        # Separadores horizontales
        if linea_str in ("---", "***", "___"):
            elementos.append(Spacer(1, 4))
            elementos.append(
                HRFlowable(
                    width="100%",
                    thickness=0.5,
                    color=colors.HexColor("#E2E8F0"),
                    spaceBefore=4,
                    spaceAfter=4,
                )
            )
            i += 1
            continue

        # Imágenes Markdown ![alt](path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", linea_str)
        if m_img:
            alt_text = m_img.group(1)
            rel_path = m_img.group(2)
            img_path = RAIZ / rel_path
            if img_path.exists():
                try:
                    with PILImage.open(img_path) as im:
                        orig_w, orig_h = im.size
                    ancho_disp = letter[0] - 80
                    escala = ancho_disp / orig_w
                    ancho_final = ancho_disp
                    alto_final = orig_h * escala
                    if alto_final > 250:
                        factor = 250 / alto_final
                        alto_final = 250
                        ancho_final = ancho_final * factor

                    rl_img = RLImage(str(img_path), width=ancho_final, height=alto_final)
                    elementos.append(Spacer(1, 4))
                    elementos.append(rl_img)
                    if alt_text:
                        p_pie = Paragraph(f"<i>Figura: {alt_text}</i>", estilo_cita)
                        elementos.append(p_pie)
                    elementos.append(Spacer(1, 6))
                except Exception as e:
                    print(f"Error cargando imagen {img_path}: {e}")
            i += 1
            continue

        # Tablas Markdown
        if linea_str.startswith("|") and linea_str.endswith("|"):
            filas_tabla = []
            while i < len(lineas) and lineas[i].strip().startswith("|") and lineas[i].strip().endswith("|"):
                raw_fila = lineas[i].strip()
                # Omitir separador de tabla markdown | :--- | :--- |
                if re.match(r"^\|(\s*[-:]+\s*\|)+$", raw_fila):
                    i += 1
                    continue
                celdas = [c.strip() for c in raw_fila.strip("|").split("|")]
                filas_tabla.append(celdas)
                i += 1

            if filas_tabla:
                num_cols = len(filas_tabla[0])
                ancho_disp = letter[0] - 80
                # Ajuste de anchos según cantidad de columnas
                if num_cols == 2:
                    col_widths = [ancho_disp * 0.35, ancho_disp * 0.65]
                elif num_cols == 3:
                    col_widths = [ancho_disp * 0.28, ancho_disp * 0.47, ancho_disp * 0.25]
                elif num_cols == 4:
                    col_widths = [ancho_disp * 0.25, ancho_disp * 0.18, ancho_disp * 0.42, ancho_disp * 0.15]
                else:
                    col_widths = [ancho_disp / num_cols] * num_cols

                data_tabla = []
                for idx_fila, f in enumerate(filas_tabla):
                    fila_pars = []
                    estilo_cel = estilo_tabla_encabezado if idx_fila == 0 else estilo_tabla_celda
                    for c in f:
                        txt_fmt = formatear_texto_md(c)
                        fila_pars.append(Paragraph(txt_fmt, estilo_cel))
                    data_tabla.append(fila_pars)

                t = Table(data_tabla, colWidths=col_widths)
                t.setStyle(
                    TableStyle([
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                        ("TOPPADDING", (0, 0), (-1, -1), 4),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ])
                )
                elementos.append(Spacer(1, 4))
                elementos.append(t)
                elementos.append(Spacer(1, 6))
            continue

        # Encabezado H1
        if linea_str.startswith("# "):
            titulo = formatear_texto_md(linea_str[2:])
            elementos.append(Paragraph(titulo, estilo_titulo))
            i += 1
            continue

        # Encabezado H2
        if linea_str.startswith("## "):
            h2 = formatear_texto_md(linea_str[3:])
            elementos.append(Spacer(1, 6))
            elementos.append(Paragraph(h2, estilo_h2))
            i += 1
            continue

        # Encabezado H3
        if linea_str.startswith("### "):
            h3 = formatear_texto_md(linea_str[4:])
            elementos.append(Spacer(1, 4))
            elementos.append(Paragraph(h3, estilo_h3))
            i += 1
            continue

        # Encabezado H4
        if linea_str.startswith("#### "):
            h4 = formatear_texto_md(linea_str[5:])
            elementos.append(Paragraph(h4, estilo_h4))
            i += 1
            continue

        # Citas bloque >
        if linea_str.startswith(">"):
            cita = formatear_texto_md(linea_str.lstrip(">").strip())
            elementos.append(Paragraph(cita, estilo_cita))
            i += 1
            continue

        # Viñetas
        if linea_str.startswith(("- ", "* ", "• ")):
            vineta = formatear_texto_md(linea_str[2:])
            elementos.append(Paragraph(f"• {vineta}", estilo_cuerpo))
            i += 1
            continue

        # Viñetas numeradas (1. 2. etc.)
        if re.match(r"^\d+\.\s+", linea_str):
            elementos.append(Paragraph(formatear_texto_md(linea_str), estilo_cuerpo))
            i += 1
            continue

        # Párrafo normal
        if linea_str:
            elementos.append(Paragraph(formatear_texto_md(linea_str), estilo_cuerpo))
        else:
            elementos.append(Spacer(1, 3))

        i += 1

    doc.build(elementos, canvasmaker=NumeradorCanvas)
    print(f"[OK] Archivo PDF generado exitosamente: {ARCHIVO_PDF}")


if __name__ == "__main__":
    construir_pdf()
