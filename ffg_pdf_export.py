"""PDF-Export (fpdf2, Kernschriften: Umlaute gehen, andere Sonderzeichen werden ersetzt)."""

from fpdf import FPDF

import ffg_constants as C

_REPLACE = {"–": "-", "—": "-", "≥": ">=", "≤": "<=", "→": "->", "×": "x", "·": "*", "„": '"', "“": '"', "’": "'", "≈": "~", "−": "-"}


def _latin(text):
    for a, b in _REPLACE.items():
        text = text.replace(a, b)
    return text.encode("latin-1", "replace").decode("latin-1")


def build_pdf(settings, rows, opt_note, cycle):
    """settings: dict der Reglerwerte; rows: Liste {name, value, pct}; opt_note: Satz zur Güte des Programms; cycle: (mu, Familienfolge) oder None."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, _latin("Fruchtfolge im Gemüsegarten"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, _latin("Modellrechnung mit erfundenen Erträgen und Vorfrucht-Faktoren (Anbaupausen nach einem Merkblatt). Keine Anbauempfehlung."),
                   new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Einstellungen", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, _latin("; ".join(f"{k} = {v}" for k, v in settings.items())), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Strategien", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 8)
    for head, wd in (("Strategie", 100), ("Ertrag", 30), ("zum Optimum", 35)):
        pdf.cell(wd, 5, head, border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 8)
    for r in rows:
        pdf.cell(100, 5, _latin(r["name"])[:60], border=1)
        pdf.cell(30, 5, f"{r['value']:.1f}", border=1)
        pdf.cell(35, 5, "" if r.get("pct") is None else f"{r['pct']:+.1f} %", border=1)
        pdf.ln()
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, _latin(opt_note), new_x="LMARGIN", new_y="NEXT")
    if cycle is not None:
        mu, seq = cycle
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 6, _latin("Dauerzyklus eines Einzelbeetes (Karp)"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(0, 5, _latin(f"{mu:.3f} Ertrag je Jahr, Zyklus: " + ", ".join(C.FAM[f] for f in seq)), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
