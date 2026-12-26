"""Konstanten: Familien, Erträge, Anbaupausen, Vorfrucht-Faktoren, Regler-Grenzen, Farben und Presets.

Anbaupausen: Merkblatt „Fruchtfolgen im Gemüsebau“ (Südtiroler Bauernbund, Wissensstand Oktober 2022); Spannen unteres und oberes Ende.
Eine Pause von k Jahren heißt: mindestens k Jahre ohne dieselbe Familie auf dem Beet, Rückkehr frühestens im Jahr k + 1 danach.
Alle anderen Zahlen (Erträge, Vorfrucht-Faktoren, Überangebot) sind ANNAHMEN."""

FAM = ("Kohl", "Nachtschatten", "Kürbis", "Wurzelgemüse", "Zwiebel", "Hülsenfrucht", "Gründüngung")
NF = len(FAM)
GRUEN = 6                                   # Index der Gründüngung (keine Anbaupause, kein Ertrag)
BASE = (10.0, 12.0, 8.0, 7.0, 6.0, 5.0, 0.0)  # Basisertrag je Beet und Jahr (erfundene Einheiten)
ZEHRER = ("stark", "stark", "stark", "mittel", "mittel", "sammler", "sammler")
PAUSE_LOW = (4, 4, 4, 4, 4, 3, 1)           # Jahre ohne die Familie; Merkblatt, unteres Ende der Spannen (Kreuzblütler 4–5, Nachtschatten 4, Kürbis 4–5, Möhre 4–5, Lauch 4, Bohne 3–4; Erbse 5–6 wird nicht gerechnet)
PAUSE_HIGH = (5, 4, 5, 5, 4, 4, 1)          # Merkblatt, oberes Ende
USUAL_ORDER = (1, 0, 3, 4, 5)               # angenommene Vierfelder-Folge, um ein Feld verlängert: Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht

# Regler: Minimum, Maximum, Standard
BEDS_MIN, BEDS_MAX, DEFAULT_BEDS = 2, 6, 4
YEARS_MIN, YEARS_MAX, DEFAULT_YEARS = 6, 24, 12
STRENGTH_MIN, STRENGTH_MAX, DEFAULT_STRENGTH = 0.0, 2.0, 1.0   # Stärke der Vorfrucht-Wirkung (1 = Grundannahme)
SAT_MIN, SAT_MAX, DEFAULT_SAT = 0.0, 1.0, 0.5                   # Überangebot als Anteil des Basisertrags
KOHL_MIN, KOHL_MAX, DEFAULT_KOHL = 3, 7, 4                      # Anbaupause des Kohls (Jahre)
PAUSE_LOWER, PAUSE_UPPER = 0, 1                                  # Auswahl der Pausen der übrigen Familien
DEFAULT_PAUSE_SET = PAUSE_LOWER
HORIZON_MIN, HORIZON_MAX, DEFAULT_HORIZON = 1, 6, 3             # Planungshorizont der rollierenden Strategie

OPT_TIME_LIMIT = 30.0     # Sekunden für das exakte Programm in der App (Tests verkleinern es)
ROLL_TIME_LIMIT = 10.0    # Sekunden je Teilproblem der rollierenden Strategie
GRID_YEARS = 12           # das vorgerechnete Raster gilt für 12 Jahre
GRID_BEDS = (2, 3, 4, 5, 6)
GRID_STRENGTH = (0.0, 0.5, 1.0, 1.5, 2.0)

# Farben je Option (Plan-Raster der App), hell genug für Text in dunkler Schrift
FAM_COLORS = ("#8fbf8f", "#e07b6a", "#f0c36b", "#e8a35f", "#c9b3e0", "#7fb7d6", "#b9b9b9")

PRESETS = {
    "Standard (4 Beete, 12 Jahre)": {},
    "Ohne Vorfrucht-Wirkung": {"strength": 0.0},
    "Schwache Vorfrucht": {"strength": 0.5},
    "Starke Vorfrucht": {"strength": 2.0},
    "Fünf Beete": {"beds": 5},
    "Sechs Beete": {"beds": 6},
    "Längere Anbaupausen (Merkblatt, oberes Ende)": {"pause_set": PAUSE_UPPER, "kohl": 5},
}
PRESET_HELP = {
    "Standard (4 Beete, 12 Jahre)": "Vier Beete, zwölf Jahre, Vorfrucht-Wirkung 1, Überangebot 0,5, Anbaupausen nach dem unteren Ende der Spannen des Merkblatts.",
    "Ohne Vorfrucht-Wirkung": "Die Vorfrucht ändert den Ertrag nicht (Stärke 0): die Gier verliert nur noch durch die Anbaupausen, bei vier Beeten 3,12 %.",
    "Schwache Vorfrucht": "Halbe Vorfrucht-Wirkung (Stärke 0,5).",
    "Starke Vorfrucht": "Doppelte Vorfrucht-Wirkung (Stärke 2): Gier verliert am meisten, die Reihenfolge entscheidet.",
    "Fünf Beete": "Fünf Beete: die beste feste Folge hat wie bei vier Beeten fünf Jahre; sie liegt bei Stärke 1 0,24 % unter dem Optimum, die Gier 12,70 %.",
    "Sechs Beete": "Sechs Beete: die beste feste Folge hat sechs Jahre; eine feste Fünfjahresfolge läge bei Stärke 1 4,97 % darunter.",
    "Längere Anbaupausen (Merkblatt, oberes Ende)": "Anbaupausen am oberen Ende der Spannen des Merkblatts (Kohl 5, Nachtschatten 4, Kürbis 5, Wurzelgemüse 5, Zwiebel 4, Hülsenfrucht 4 Jahre ohne dieselbe Familie).",
}
