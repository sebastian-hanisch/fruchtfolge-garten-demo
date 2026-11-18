"""Kennzahlen und Verdikte (reine Funktionen; tests/test_verdicts.py prüft jede Schwelle und jede Zahl im Text)."""


def pct_vs(value, optimum):
    """Abstand zum Optimum in Prozent (negativ = schlechter); None bei Optimum 0."""
    if optimum == 0:
        return None
    return 100.0 * (value / optimum - 1.0)


def gier_verdikt(gier_pct, strength=None):
    """Satz zur Gier: gier_pct = Abstand der Gier zum Optimum in Prozent (negativ), strength = Stärke der Vorfrucht-Wirkung (nur für den Zusatz bei kleinem
    Abstand). Rückgabe (Art, Text), Art: success | info | warning."""
    if gier_pct is None:
        return "info", "Das Optimum hat den Ertrag 0: ein Vergleich in Prozent ist nicht möglich."
    loss = -gier_pct
    if loss >= 10.0:
        return "warning", (
            f"**Gier verliert deutlich:** {loss:.1f} % unter dem Optimum. Wer jedes Jahr und jedes Beet das beste zulässige Gemüse wählt, "
            "nimmt der Vorfrucht-Wirkung und den Anbaupausen die Zukunft."
        )
    if loss >= 3.0:
        return "info", f"**Gier verliert spürbar:** {loss:.1f} % unter dem Optimum."
    text = f"**Gier reicht fast:** nur {loss:.1f} % unter dem Optimum."
    if strength is not None and strength <= 0.5:
        text += " Die Vorfrucht-Wirkung ist hier schwach; dann lohnt vorausschauende Planung wenig."
    return "success", text


def passung_verdikt(beds, best_len, best_pct, short_len=None, short_pct=None):
    """Satz zu Beetzahl und Folgenlänge: best_len = Länge der besten festen Folge, best_pct = ihr Abstand zum Optimum (negativ).
    short_len, short_pct: die kürzeste zulässige feste Folge und ihr Abstand (nur genannt, wenn sie nicht die beste ist).
    Passt: die Folge hat mindestens so viele Jahre wie Beete (sonst steht dieselbe Familie im selben Jahr auf zwei Beeten)."""
    if best_pct is None:
        return "info", "Keine feste Folge ist zulässig (die Anbaupausen sind länger als jede getestete Folge)."
    gap = max(0.0, -best_pct)
    if best_len >= beds:
        text = f"**Beetzahl und Folgenlänge passen:** die beste feste Folge hat {best_len} Jahre bei {beds} Beeten und liegt {gap:.1f} % unter dem Optimum."
        return ("success" if gap < 3.0 else "info"), text
    text = f"**Beetzahl und Folgenlänge passen nicht:** die beste feste Folge hat {best_len} Jahre bei {beds} Beeten und liegt {gap:.1f} % unter dem Optimum."
    if short_len is not None and short_pct is not None and short_len != best_len:
        text += f" Die kürzeste zulässige feste Folge ({short_len} Jahre) läge {max(0.0, -short_pct):.1f} % darunter."
    return ("warning" if gap >= 3.0 else "info"), text


def usual_verdikt(usual_pct):
    """Satz zur gängigen Folge (Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht, fünf Jahre); None = wegen der Anbaupausen nicht zulässig."""
    if usual_pct is None:
        return "info", "Die gängige Fünfjahresfolge ist hier nicht zulässig: eine Anbaupause ist länger als vier Jahre."
    return "info", f"**Gängige Fünfjahresfolge** (Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht): {max(0.0, -usual_pct):.1f} % unter dem Optimum."


def lueckentext(info):
    """Hinweis zur Lösungsgüte des exakten Programms: info = {status, gap, seconds}."""
    if info is None:
        return ""
    if info["status"] == 0:
        return f"Das exakte Programm ist bis zum Optimum gelöst ({info['seconds']:.1f} s)."
    gap = info.get("gap")
    gap_text = f", Lücke zur Schranke höchstens {gap:.1f} %" if gap is not None else ""
    return f"Das exakte Programm hat das Zeitlimit erreicht ({info['seconds']:.0f} s): beste gefundene Lösung{gap_text}. Die Prozentwerte beziehen sich auf sie."
