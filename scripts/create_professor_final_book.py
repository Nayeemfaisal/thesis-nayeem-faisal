#!/usr/bin/env python3
"""Build the professor-final book while preserving the original thesis pages."""

from pathlib import Path
from io import BytesIO

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "output/pdf/Nayeem-Faisal-Thesis-Print-Final.pdf"
OUTPUT = ROOT / "output/pdf/Nayeem-Faisal-Thesis-Professor-Final-Book.pdf"

PINK = colors.HexColor("#ff004f")
NAVY = colors.HexColor("#101828")
BLUE = colors.HexColor("#1686a8")
PALE_BLUE = colors.HexColor("#edf7fa")
PALE_PINK = colors.HexColor("#fff0f4")
GREY = colors.HexColor("#5b6472")
LINE = colors.HexColor("#cbd5df")


def register_fonts():
    regular = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
    bold = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("ThesisSans", str(regular)))
        pdfmetrics.registerFont(TTFont("ThesisSans-Bold", str(bold)))
        return "ThesisSans", "ThesisSans-Bold"
    return "Helvetica", "Helvetica-Bold"


FONT, FONT_BOLD = register_fonts()


class NumberedDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="main")
        self.addPageTemplates(PageTemplate(id="annex", frames=[frame], onPage=self.decorate))

    def decorate(self, canvas, doc):
        width, height = A4
        canvas.saveState()
        canvas.setFont(FONT_BOLD, 16)
        canvas.setFillColor(PINK)
        canvas.drawString(22 * mm, height - 19 * mm, "THA")
        canvas.setFont(FONT, 5.8)
        canvas.drawString(36 * mm, height - 17 * mm, "Technische Hochschule")
        canvas.drawString(36 * mm, height - 20 * mm, "Augsburg")
        canvas.setStrokeColor(BLUE)
        canvas.setLineWidth(0.7)
        canvas.line(22 * mm, height - 25 * mm, width - 22 * mm, height - 25 * mm)
        canvas.setFont(FONT_BOLD, 6.3)
        canvas.setFillColor(BLUE)
        canvas.drawRightString(width - 22 * mm, height - 18 * mm, "ERGÄNZENDE NACHWEISE")
        canvas.setFont(FONT_BOLD, 6.3)
        canvas.setFillColor(GREY)
        canvas.drawString(22 * mm, 13 * mm, "NAYEEM FAISAL")
        canvas.drawRightString(width - 22 * mm, 13 * mm, f"A{doc.page}")
        canvas.restoreState()


styles = getSampleStyleSheet()
title = ParagraphStyle("title", parent=styles["Title"], fontName=FONT_BOLD, fontSize=20, leading=23, textColor=NAVY, alignment=TA_LEFT, spaceAfter=5 * mm)
eyebrow = ParagraphStyle("eyebrow", parent=styles["Normal"], fontName=FONT_BOLD, fontSize=7.5, leading=9, textColor=PINK, spaceAfter=2 * mm)
h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontName=FONT_BOLD, fontSize=11, leading=13, textColor=NAVY, spaceBefore=2.2 * mm, spaceAfter=1.5 * mm)
body = ParagraphStyle("body", parent=styles["BodyText"], fontName=FONT, fontSize=8.5, leading=12, textColor=NAVY, spaceAfter=2 * mm)
small = ParagraphStyle("small", parent=body, fontSize=7.1, leading=9.1, spaceAfter=0)
small_bold = ParagraphStyle("small_bold", parent=small, fontName=FONT_BOLD)
note = ParagraphStyle("note", parent=body, fontSize=7.3, leading=9.5, textColor=GREY, borderColor=LINE, borderWidth=0.5, borderPadding=6, backColor=colors.HexColor("#f7f9fb"))
caption = ParagraphStyle("caption", parent=small, fontName=FONT, fontSize=6.7, leading=8.2, textColor=GREY, alignment=TA_LEFT, spaceBefore=1.5 * mm, spaceAfter=2.5 * mm)
card_title = ParagraphStyle("card_title", parent=small_bold, fontSize=7.2, leading=8.4, textColor=colors.white, alignment=TA_LEFT)
card_body = ParagraphStyle("card_body", parent=small, fontSize=6.6, leading=8.1, textColor=NAVY, alignment=TA_LEFT)
table_header = ParagraphStyle("table_header", parent=small_bold, fontSize=7.1, leading=8.6, textColor=colors.white, alignment=TA_LEFT)


def p(text, style=body):
    return Paragraph(text, style)


def table(rows, widths, header=True, font_size=6.8):
    converted = []
    for r_index, row in enumerate(rows):
        converted.append([p(str(cell), table_header if header and r_index == 0 else small) for cell in row])
    result = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ]
    for idx in range(1, len(rows)):
        commands.append(("BACKGROUND", (0, idx), (-1, idx), PALE_BLUE if idx % 2 else colors.white))
    result.setStyle(TableStyle(commands))
    return result


def flow_row(nodes, width=164 * mm, accent=PINK):
    """Create a compact left-to-right vector flow with wrapped text."""
    arrow_width = 5 * mm
    node_width = (width - arrow_width * (len(nodes) - 1)) / len(nodes)
    row = []
    for index, (label, text) in enumerate(nodes):
        cell = Table(
            [[p(label, card_title)], [p(text, card_body)]],
            colWidths=[node_width],
            rowHeights=[8 * mm, 18 * mm],
        )
        cell.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, 0), accent),
            ("BACKGROUND", (0, 1), (0, 1), colors.HexColor("#f7f9fb")),
            ("BOX", (0, 0), (-1, -1), 0.6, accent),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        row.append(cell)
        if index < len(nodes) - 1:
            row.append(p("&#8594;", ParagraphStyle("arrow", parent=small_bold, fontSize=13, textColor=accent, alignment=1)))
    result = Table([row], colWidths=sum(([node_width, arrow_width] for _ in nodes[:-1]), []) + [node_width])
    result.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return result


def card_grid(cards, columns=2, width=164 * mm, accent=BLUE):
    gap = 4 * mm
    cell_width = (width - gap * (columns - 1)) / columns
    rows = []
    for start in range(0, len(cards), columns):
        row = []
        for offset in range(columns):
            index = start + offset
            if index < len(cards):
                heading, text = cards[index]
                cell = Table([[p(heading, small_bold)], [p(text, card_body)]], colWidths=[cell_width], rowHeights=[7 * mm, 16 * mm])
                cell.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (0, 0), PALE_BLUE),
                    ("BACKGROUND", (0, 1), (0, 1), colors.white),
                    ("BOX", (0, 0), (-1, -1), 0.55, accent),
                    ("LINEBEFORE", (0, 0), (0, -1), 2.2, accent),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]))
                row.append(cell)
            else:
                row.append("")
            if offset < columns - 1:
                row.append("")
        rows.append(row)
    widths = []
    for index in range(columns):
        widths.append(cell_width)
        if index < columns - 1:
            widths.append(gap)
    result = Table(rows, colWidths=widths, rowHeights=[23 * mm] * len(rows), hAlign="LEFT")
    result.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return result


def build_annex():
    data = BytesIO()
    doc = NumberedDocTemplate(
        data,
        pagesize=A4,
        leftMargin=22 * mm,
        rightMargin=22 * mm,
        topMargin=33 * mm,
        bottomMargin=20 * mm,
        title="Ergänzende Nachweise zur Bachelorarbeit",
        author="Nayeem Faisal",
    )
    story = []

    story += [p("ANHANG A", eyebrow), p("Forschungslogik und eigener Beitrag", title)]
    story += [p("Die Forschungsfrage folgt der in Abbildung A.1 dargestellten Beweiskette.", body)]
    story += [flow_row([
        ("PROBLEM", "Begrenzte reale Batteriedaten erschweren robuste RUL-Modelle."),
        ("FRAGE", "Bewahrt eine Gaussian-Copula-Pipeline relevante Beziehungen?"),
        ("METHODE", "Reale Daten, Synthese, Qualitätsprüfung, LSTM und XGBoost."),
        ("NACHWEIS", "Korrelationen, Frobenius-Norm, RMSE, MAE und R²."),
        ("GRENZE", "Gültig für Datensatz und dokumentierte Versuchskonfiguration."),
    ])]
    story += [p("Abbildung A.1: Forschungslogik vom Problem bis zur Geltungsgrenze. Quelle: eigene Darstellung auf Grundlage der Hauptarbeit.", caption)]
    story += [p("Leitende Forschungsfrage", h2), p("In welchem Umfang kann eine auf Gaussian Copula basierende Pipeline relevante statistische Beziehungen eines realen Lithium-Ionen-Batterie-Benchmarkdatensatzes in synthetischen Daten bewahren, und wie unterscheiden sich LSTM und XGBoost bei der dokumentierten RUL-Prognose?", note)]
    story += [p("Vier messbare Ziele", h2), card_grid([
        ("01 · DATEN VERSTEHEN", "Spalten, Typen, Verteilungen und Degradationsbeziehungen untersuchen."),
        ("02 · DATEN SYNTHETISIEREN", "Gaussian Copula konfigurieren und 100.000 synthetische Zeilen erzeugen."),
        ("03 · TREUE MESSEN", "Korrelationen, Frobenius-Norm, fehlende Werte und Abweichungen prüfen."),
        ("04 · MODELLE VERGLEICHEN", "LSTM und XGBoost mit RMSE, MAE, R² und angepasstem R² bewerten."),
    ])]
    story += [p("Abbildung A.2: Messbare Arbeitsziele und zugehörige Nachweise.", caption)]
    story += [p("Beitragsgrenze", h2), table([
        ["Externe Grundlage", "Eigenständiger Beitrag", "Nicht beansprucht"],
        ["Benchmarkdaten, Literatur und Softwarebibliotheken", "Konfiguration, Vorverarbeitung, Synthese-Workflow, Analyse, Modellvergleich und Interpretation", "Universelle Modellüberlegenheit oder zertifizierte BMS-Einsatzreife"],
    ], [48 * mm, 70 * mm, 46 * mm])]
    story += [PageBreak()]

    story += [p("ANHANG B", eyebrow), p("Verifikation, Validierung und Ergebnisgrenzen", title)]
    story += [p("Abbildung B.1 trennt Funktionsprüfung und wissenschaftliche Eignungsbewertung.", body)]
    story += [p("VERIFIKATION · Wurde die Pipeline korrekt umgesetzt?", h2), flow_row([
        ("SCHEMA", "Spalten, Typen und Eingabestruktur prüfen."),
        ("INTEGRITÄT", "Nach Geräte-ID und RUL sortieren."),
        ("FILTER", "Inkonsistente Dekrementwerte entfernen."),
        ("ARCHIV", "Notebook, Daten, Versionen und Ausgaben sichern."),
    ], accent=BLUE)]
    story += [Spacer(1, 3 * mm), p("VALIDIERUNG · Löst die Pipeline den untersuchten Zweck plausibel?", h2), flow_row([
        ("SYNTHETISCHE TREUE", "Korrelationen und Frobenius-Norm vergleichen."),
        ("MODELLLEISTUNG", "RMSE, MAE, R² und angepasstes R² berichten."),
        ("FEHLERANALYSE", "Abweichende Beziehungen und Grenzen offenlegen."),
    ], accent=PINK)]
    story += [p("Abbildung B.1: Zwei getrennte Prüflinien für Verifikation und Validierung.", caption)]
    story += [p("Ergebnisübersicht", h2), card_grid([
        ("−0,999 / −0,999", "Cycle Index ↔ RUL in realen und synthetischen Daten."),
        ("1,321", "Frobenius-Norm; keine fehlenden Werte in den verglichenen Matrizen."),
        ("XGBOOST · R² 0,9280", "RMSE 87,133 · MAE 24,760 in der dokumentierten Ausführung."),
        ("LSTM · R² 0,9308", "RMSE 85,405 · MAE 15,554; im dokumentierten Vergleich stärker."),
    ])]
    story += [p("Abbildung B.2: Zentrale aufgezeichnete Kennzahlen; keine neue Berechnung.", caption)]
    story += [p("Geltungsgrenze", h2), p("Ein Benchmarkdatensatz und eine Versuchskonfiguration erlauben keine Aussage über universelle Modellüberlegenheit. Synthetische Daten ersetzen keine unabhängige externe Validierung und die Ergebnisse sind keine Freigabe für sicherheitskritische Wartungsentscheidungen.", note), PageBreak()]

    story += [p("ANHANG C", eyebrow), p("Zwei reproduzierbare End-to-End-Beispiele", title)]
    story += [p("Die zwei Abläufe in Abbildung C.1 verwenden denselben Browser-Prototyp, liefern jedoch bewusst unterschiedliche Ausgaben.", body)]
    story += [p("BEISPIEL 1 · THESIS-KOMPATIBLER RUL-DATENSATZ", h2), flow_row([
        ("1 · ÖFFNEN", "Online-Prototyp im Browser öffnen."),
        ("2 · LADEN", "battery-rul-sample.csv oder eigene passende CSV."),
        ("3 · PRÜFEN", "Schema, Qualität, Verlauf und Warnungen."),
        ("4 · SCHÄTZEN", "RUL nur bei ausreichender Modellkompatibilität."),
        ("5 · EXPORT", "Analysierte CSV und JSON-Bericht lokal speichern."),
    ], accent=PINK)]
    story += [Spacer(1, 4 * mm), p("BEISPIEL 2 · ALLGEMEINE BATTERIE-TELEMETRIE", h2), flow_row([
        ("1 · ÖFFNEN", "Denselben Prototyp verwenden."),
        ("2 · LADEN", "battery-telemetry-demo.csv hochladen."),
        ("3 · PROFIL", "Zeit, Spannung, Strom, Temperatur, Kapazität."),
        ("4 · SICHTPRÜFUNG", "Vollständigkeit, Bereiche und Signaldiagramm."),
        ("5 · EXPORT", "Qualitätsbericht ohne erfundene RUL speichern."),
    ], accent=BLUE)]
    story += [p("Abbildung C.1: Zwei vollständige Nutzungsabläufe mit getrennten Ergebnisarten.", caption)]
    story += [p("Ergebnisentscheidung", h2), table([
        ["Erkannte Eingabe", "Ausgabe", "Interpretationsgrenze"],
        ["Cycle_Index und mindestens drei Thesis-Merkmale", "RUL-Zustandsbericht mit Modellschätzung", "Forschungsdemonstration; keine sicherheitskritische Freigabe"],
        ["Telemetrie- oder allgemeine CSV", "Datenqualitätsprofil und Signalübersicht", "Keine RUL-Schätzung ohne ausreichende Modellmerkmale"],
    ], [52 * mm, 55 * mm, 57 * mm])]
    story += [Spacer(1, 2 * mm), p("Fehlerbehebung: CSV mit Kopfzeile und Kommatrennung verwenden; Dezimalwerte numerisch speichern. Es werden höchstens die ersten 100.000 Datenzeilen analysiert. Die Demo-Datei ist Funktionsnachweis, kein experimenteller Thesis-Datensatz.", note), PageBreak()]

    story += [p("ANHANG D", eyebrow), p("Abgabepaket und Bewertungsmatrix", title)]
    story += [p("Abbildung D.1 ordnet jedes Prüfkriterium einem konkreten Artefakt zu.", body)]
    story += [flow_row([
        ("THESIS", "91-seitige Druckfassung mit Erklärungen."),
        ("CODE", "Repository und nachvollziehbare Versionshistorie."),
        ("DATEN", "Eingaben, Beispiele und Herkunftshinweise."),
        ("PROTOTYP", "Zwei ausführbare Browser-Anwendungsfälle."),
        ("ANLEITUNG", "README, Abhängigkeiten und Exportwege."),
    ], accent=BLUE)]
    story += [p("Abbildung D.1: Elektronisches Abgabepaket und Reproduzierbarkeitskette.", caption)]
    story += [p("Praktisches Prüfraster", h2), table([
        ["Prüfkriterium", "Status", "Nachweis"],
        ["Problem, Forschungsfrage und messbare Ziele", "ERFÜLLT", "Anhang A und Einleitung"],
        ["Abgrenzung des Eigenbeitrags", "ERFÜLLT", "Beitragsgrenze in Anhang A"],
        ["Methodenbegründung", "ERFÜLLT", "Kapitel 2–5 und Modellvergleich"],
        ["Verifikation und Validierung", "ERFÜLLT", "Anhang B und aufgezeichnete Kennzahlen"],
        ["Zwei vollständige Beispiele", "ERFÜLLT", "Anhang C und Online-Prototyp"],
        ["Externe Generalisierung", "OFFEN", "Unabhängige Batteriedatensätze als Folgearbeit"],
    ], [65 * mm, 25 * mm, 74 * mm])]
    story += [p("Abbildung D.2: Zielerreichung mit offener Grenze statt unbelegter Vollständigkeitsbehauptung.", caption)]
    story += [p("Pflichtkriterien", h2), card_grid([
        ("NACHVOLLZIEHBAR", "Forschungsfrage, Eigenbeitrag, Methodik und Grenzen klar zuordnen."),
        ("REPRODUZIERBAR", "Daten, Code, Beispiele, Abhängigkeiten und Exporte gemeinsam bereitstellen."),
    ])]
    story += [p("Empfohlene Erweiterungen", h2), p("Unabhängige Datensätze, batteriebezogene oder chronologische Train/Test-Trennung, Unsicherheitsanalyse und Ablationsstudien. Diese Punkte sind nicht als bereits erreichte Ergebnisse dargestellt.", note)]

    doc.build(story)
    data.seek(0)
    return data


def main():
    if not SOURCE.exists():
        raise SystemExit(f"Source PDF missing: {SOURCE}")
    source = PdfReader(str(SOURCE))
    if len(source.pages) < 3:
        raise SystemExit("Source PDF is unexpectedly short")
    annex = PdfReader(build_annex())
    if len(annex.pages) != 4:
        raise SystemExit(f"Expected four annex pages, got {len(annex.pages)}")

    writer = PdfWriter()
    for page in source.pages[:-2]:
        writer.add_page(page)
    for page in annex.pages:
        writer.add_page(page)
    for page in source.pages[-2:]:
        writer.add_page(page)

    writer.add_metadata({
        "/Title": "Bachelor Thesis – Professor Final Book",
        "/Author": "Nayeem Faisal",
        "/Subject": "Lithium-ion battery remaining useful life prediction",
    })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("wb") as handle:
        writer.write(handle)
    print(f"Created {OUTPUT} ({len(writer.pages)} pages)")


if __name__ == "__main__":
    main()
