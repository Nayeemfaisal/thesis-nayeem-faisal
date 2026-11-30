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


def p(text, style=body):
    return Paragraph(text, style)


def table(rows, widths, header=True, font_size=6.8):
    converted = []
    for r_index, row in enumerate(rows):
        converted.append([p(str(cell), small_bold if header and r_index == 0 else small) for cell in row])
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

    story += [p("ANHANG A", eyebrow), p("Forschungsrahmen und Abgrenzung des eigenen Beitrags", title)]
    story += [p("Leitende Forschungsfrage", h2), p("In welchem Umfang kann eine auf Gaussian Copula basierende Pipeline relevante statistische Beziehungen eines realen Lithium-Ionen-Batterie-Benchmarkdatensatzes in synthetischen Daten bewahren, und wie unterscheiden sich LSTM und XGBoost bei der dokumentierten Prognose der Restlebensdauer (RUL)?")]
    story += [p("Messbare Arbeitsziele", h2), table([
        ["Ziel", "Nachweis in der Thesis"],
        ["Reale Daten verstehen", "Spalten, Datentypen, Verteilungen und Degradationsbeziehungen untersuchen."],
        ["Synthetische Daten erzeugen", "Gaussian Copula Synthesizer konfigurieren und 100.000 synthetische Zeilen erzeugen."],
        ["Treue prüfen", "Korrelationen, Frobenius-Norm, fehlende Werte und abweichende Beziehungen vergleichen."],
        ["Modelle bewerten", "LSTM und XGBoost mit RMSE, MAE, R² und angepasstem R² vergleichen."],
    ], [44 * mm, 120 * mm])]
    story += [p("Abgrenzung", h2), table([
        ["Nicht als eigener Beitrag beansprucht", "Eigenständiger Beitrag dieser Thesis", "Nachweisgrenze"],
        ["Benchmarkdaten, zitierte Verfahren und externe Softwarebibliotheken.", "Konfiguration, Vorverarbeitung, Synthese-Workflow, Analyse, Modellimplementierung, Vergleich und Interpretation.", "Ergebnisse gelten für den dokumentierten Datensatz und die aufgezeichnete Versuchskonfiguration; keine universelle BMS-Zertifizierung."],
    ], [52 * mm, 58 * mm, 54 * mm])]
    story += [Spacer(1, 2 * mm), p("Die Hauptarbeit und ihre wissenschaftlichen Aussagen bleiben unverändert. Dieser Anhang macht die bereits dokumentierte Fragestellung, die Ziele und die Beitragsgrenze für die Begutachtung explizit.", note), PageBreak()]

    story += [p("ANHANG B", eyebrow), p("Verifikation, Validierung und Grenzen", title)]
    story += [p("Verifikation beantwortet: Wurde die Pipeline wie vorgesehen umgesetzt?", h2), table([
        ["Prüfung", "Beobachtbarer Nachweis"],
        ["Schema und Einlesen", "Spalten, Typen und Eingabestruktur werden vor der Modellierung geprüft."],
        ["Datenintegrität", "Sortierung nach Geräte-ID und RUL; Prüfung der abnehmenden RUL über Zyklen."],
        ["Nachbearbeitung", "Inkonsistente positive Dekrementwerte werden gefiltert; fehlende Werte werden kontrolliert."],
        ["Reproduzierbarkeit", "Notebook, Datendateien, Abhängigkeiten, Modellartefakt und Ausgabedokument werden gemeinsam bereitgestellt."],
    ], [48 * mm, 116 * mm])]
    story += [p("Validierung beantwortet: Sind die Ergebnisse für den untersuchten Zweck plausibel?", h2), table([
        ["Kennzahl", "Reale / synthetische oder Modellwerte", "Einordnung"],
        ["Cycle Index ↔ RUL", "−0,999 / −0,999", "Zentrale Degradationsrichtung bleibt erhalten."],
        ["Korrelationsmatrizen", "Frobenius-Norm 1,321; keine fehlenden Werte", "Ähnlichkeit ist messbar, aber keine exakte Kopie."],
        ["Discharge Time ↔ RUL", "0,012 / 0,236", "Nicht jede Beziehung wird gleich stark übertragen."],
        ["XGBoost", "RMSE 87,133; MAE 24,760; R² 0,9280", "Referenzwert der dokumentierten Ausführung."],
        ["LSTM", "RMSE 85,405; MAE 15,554; R² 0,9308", "Im dokumentierten Vergleich stärker, ohne universellen Überlegenheitsanspruch."],
    ], [43 * mm, 58 * mm, 63 * mm])]
    story += [p("Geltungsgrenzen", h2), p("Die Studie verwendet einen Benchmarkdatensatz und eine dokumentierte experimentelle Konfiguration. Synthetische Daten erweitern die untersuchte Datenbasis, ersetzen aber keine externe Validierung an unabhängigen Batteriesystemen. Die Ergebnisse unterstützen Forschung und Demonstration; sie sind keine Freigabe für sicherheitskritische Wartungsentscheidungen.", note), PageBreak()]

    story += [p("ANHANG C", eyebrow), p("Zwei reproduzierbare End-to-End-Beispiele", title)]
    story += [p("Beispiel 1 · RUL-Datensatz nach Thesis-Schema", h2), table([
        ["Schritt", "Aktion", "Erwartetes Ergebnis"],
        ["1", "https://nayeemfaisal.com/thesis/prototype öffnen.", "Der deutschsprachige Battery RUL Lab Prototyp erscheint."],
        ["2", "Beispieldatei battery-rul-sample.csv herunterladen oder eigene CSV hochladen.", "Spalten und Datentypen werden erkannt; bis zu 100.000 Zeilen werden analysiert."],
        ["3", "Datenqualität, RUL-Verlauf und Modellansicht prüfen.", "Vollständigkeit, Duplikate, Wertebereiche, Warnungen und – bei passendem Schema – RUL-Schätzung werden gezeigt."],
        ["4", "Ergebnis als CSV/JSON exportieren.", "Ein nachvollziehbares Analyseartefakt wird lokal gespeichert."],
        ["5", "Warnungen interpretieren.", "Ergebnisse bleiben auf Demonstration und dokumentiertes Modell begrenzt; keine sicherheitskritische Freigabe."],
    ], [13 * mm, 76 * mm, 75 * mm])]
    story += [p("Beispiel 2 · Allgemeine Batterie-Telemetrie", h2), table([
        ["Schritt", "Aktion", "Erwartetes Ergebnis"],
        ["1", "battery-telemetry-demo.csv herunterladen und hochladen.", "Zeitstempel sowie Spannung, Strom, Temperatur und Kapazität werden erkannt."],
        ["2", "Universalprofil verwenden.", "Der Prototyp prüft Datentypen, Vollständigkeit, Duplikate und Wertebereiche, ohne RUL zu erfinden."],
        ["3", "Diagramm und Spaltenprofil prüfen.", "Eine geeignete numerische Messgröße wird visualisiert; jede Spalte erhält ein Profil."],
        ["4", "Qualitätsbericht exportieren.", "Der Bericht dokumentiert die Eingabedatei und gefundene Datenqualitätsprobleme."],
        ["5", "Grenze beachten.", "Die Demo-Datei dient ausschließlich der Funktionsprüfung und ist kein experimenteller Thesis-Nachweis."],
    ], [13 * mm, 76 * mm, 75 * mm])]
    story += [Spacer(1, 2 * mm), p("Fehlerbehebung: CSV mit Kopfzeile und Kommatrennung verwenden; Dezimalwerte als Zahlen speichern; bei großen Dateien nur die ersten 100.000 Datenzeilen analysieren. Der Browser muss ausreichend freien Arbeitsspeicher besitzen.", note), PageBreak()]

    story += [p("ANHANG D", eyebrow), p("Abgabematrix und praktische Bewertung", title)]
    story += [p("Elektronisches Abgabepaket", h2), table([
        ["Bestandteil", "Datei / Ort", "Zweck"],
        ["Druckfassung", "Nayeem-Faisal-Thesis-Professor-Final-Book.pdf", "Lesbare Arbeit mit Anhängen und Erklärungen."],
        ["Quellcode", "github.com/Nayeemfaisal/thesis-nayeem-faisal", "Implementierung, Website und Versionshistorie."],
        ["Demonstrator", "nayeemfaisal.com/thesis/prototype", "Zwei nachvollziehbare CSV-Anwendungsfälle."],
        ["Daten", "data/ und bereitgestellte CSV-Beispiele", "Eingabe- und Demonstrationsdateien; Herkunft klar kennzeichnen."],
        ["Modellartefakt", "models/nayeem-rul-xgboost.json", "Bereitgestellte Modellstruktur für die Web-Demonstration."],
        ["Ausführung", "README und requirements.txt / package.json", "Installations- und Startanweisungen sowie Abhängigkeiten."],
    ], [35 * mm, 72 * mm, 57 * mm])]
    story += [p("Zielerreichung und Prüfraster", h2), table([
        ["Kriterium", "Status", "Bewertbarer Nachweis"],
        ["Problem und Forschungsfrage", "Erfüllt", "Einleitung, Zielsetzung und expliziter Anhang A."],
        ["Beitragsabgrenzung", "Erfüllt", "Tabelle in Anhang A; Quellen- und Werkzeugoffenlegung."],
        ["Methodenbegründung", "Erfüllt", "Kapitel 2–5 und dokumentierter Vergleich der Modellfamilien."],
        ["Verifikation und Validierung", "Erfüllt", "Integritätsprüfungen, Korrelationsvergleich und Modellkennzahlen in Anhang B."],
        ["Zwei vollständige Beispiele", "Erfüllt", "Schrittfolgen und Export in Anhang C sowie Online-Prototyp."],
        ["Externe Generalisierung", "Offen", "Als Grenze benannt; unabhängige Batteriedatensätze bleiben Folgearbeit."],
    ], [55 * mm, 24 * mm, 85 * mm])]
    story += [p("Pflicht und Empfehlung", h2), p("<b>Pflicht:</b> klare Forschungsfrage, Trennung von Vorarbeit und Thesis-Beitrag, nachvollziehbare Validierung, zwei ausführbare Beispiele, Reproduzierbarkeitsmaterial, Quellen- und Werkzeugoffenlegung. <b>Empfohlen:</b> zusätzliche externe Datensätze, batteriebezogene Train/Test-Trennung, Unsicherheitsanalyse und weitere Ablationsstudien.")]
    story += [p("Bewertungshinweis", h2), p("Eine sachgerechte Bewertung berücksichtigt wissenschaftliche Nachvollziehbarkeit, Daten- und Methodenvalidität, Reproduzierbarkeit, praktische Nutzbarkeit sowie die ehrliche Darstellung von Grenzen. Die ergänzenden Seiten ersetzen keine Prüfung durch den Betreuer.", note)]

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
