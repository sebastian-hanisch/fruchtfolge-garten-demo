"""Verdikte (reine Funktionen in ffg_evaluation.py) an handgesetzten Werten: jede Schwelle und jede Zahl im Text."""

import pytest

import ffg_evaluation as ev


def test_pct_vs_und_nenner_null():
    assert ev.pct_vs(90.0, 100.0) == pytest.approx(-10.0)
    assert ev.pct_vs(1.0, 0.0) is None


@pytest.mark.parametrize(
    "gier_pct, kind, fragment",
    [
        (-10.0, "warning", "verliert deutlich"),   # Grenze 10 % gehört zu „deutlich“
        (-9.9, "info", "verliert spürbar"),
        (-3.0, "info", "verliert spürbar"),         # Grenze 3 % gehört zu „spürbar“
        (-2.9, "success", "Gier reicht fast"),
        (0.0, "success", "Gier reicht fast"),
    ],
)
def test_gier_verdikt_schwellen(gier_pct, kind, fragment):
    k, text = ev.gier_verdikt(gier_pct)
    assert k == kind and fragment in text


def test_gier_verdikt_nennt_die_zahl_und_kennt_nenner_null():
    assert "8.6 %" in ev.gier_verdikt(-8.6)[1]
    # der Zusatz zur schwachen Vorfrucht steht nur bei kleiner Stärke
    assert "schwach" in ev.gier_verdikt(-1.0, 0.0)[1] and "schwach" not in ev.gier_verdikt(-1.0, 1.0)[1] and "schwach" not in ev.gier_verdikt(-1.0)[1]
    k, text = ev.gier_verdikt(None)
    assert k == "info" and "nicht möglich" in text


def test_passung_verdikt_passt():
    k, text = ev.passung_verdikt(4, 5, -0.3)
    assert k == "success" and "passen:" in text and "0.3 %" in text
    assert ev.passung_verdikt(5, 5, -3.5)[0] == "info"  # passt, aber über 3 % unter dem Optimum
    k, text = ev.passung_verdikt(2, 5, 0.0)  # kein „-0.0 %“ und kein „passen nicht“ bei mehr Jahren als Beeten
    assert k == "success" and "passen:" in text and "0.0 %" in text and "-0.0" not in text


def test_passung_verdikt_passt_nicht():
    k, text = ev.passung_verdikt(6, 5, -5.8, short_len=5, short_pct=-5.8)  # beste Folge kürzer als die Beetzahl: dieselbe Familie doppelt im Jahr
    assert k == "warning" and "passen nicht" in text and "5.8 %" in text
    k, text = ev.passung_verdikt(6, 6, -2.0, short_len=5, short_pct=-5.0)
    assert k == "success" and "passen:" in text
    k, text = ev.passung_verdikt(6, 5, -2.0, short_len=4, short_pct=-5.0)
    assert k == "info" and "passen nicht" in text and "kürzeste zulässige feste Folge (4 Jahre)" in text and "5.0 %" in text  # kleiner Abstand: nur Hinweis
    assert "keine" in ev.passung_verdikt(4, 0, None)[1].lower()


def test_usual_verdikt():
    assert "6.3 %" in ev.usual_verdikt(-6.3)[1] and "Fünfjahresfolge" in ev.usual_verdikt(-6.3)[1] and "-0.0" not in ev.usual_verdikt(0.0)[1]
    k, text = ev.usual_verdikt(None)
    assert k == "info" and "nicht zulässig" in text


def test_lueckentext():
    assert ev.lueckentext(None) == ""
    assert "bis zum Optimum gelöst" in ev.lueckentext({"status": 0, "gap": 0.0, "seconds": 1.2})
    t = ev.lueckentext({"status": 1, "gap": 0.8, "seconds": 30.0})
    assert "Zeitlimit" in t and "0.8 %" in t
    assert "Lücke" not in ev.lueckentext({"status": 1, "gap": None, "seconds": 30.0})
