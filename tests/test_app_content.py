"""Inhalt der App: Tabs, Kernfragen, Expander (per Titel, nie per Index), Handbeispiel, PDF-Knopf, Gleichheit von App- und README-Text."""

from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import ffg_constants as C
import ffg_texts as TX

pytestmark = pytest.mark.usefixtures("fast_limits")
ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")


@pytest.fixture(scope="module")
def at():
    a = AppTest.from_file(APP, default_timeout=300)
    a.run()
    assert not a.exception, [str(e) for e in a.exception]
    return a


def test_fuenf_tabs_in_fester_reihenfolge(at):
    assert [t.label for t in at.tabs] == ["✋ Von Hand", "🥕 Garten planen", "🔁 Dauerzyklus", "🗺️ Beetzahl und Vorfrucht", "⚠️ Grenzen"]


def test_expander_stehen_unter_ihren_titeln(at):
    labels = {e.label for e in at.expander}
    assert {
        "💬 In einfachen Worten",
        "🔧 Wie wir das erreichen – vollständiger Methodenvergleich",
        "📐 Mathematische Formulierung",
        "⚠️ Annahmen, Grenzen und bekannte Probleme",
    } <= labels


def test_drei_kernfragen_haben_ein_verdikt(at):
    texts = [e.value for e in list(at.success) + list(at.info) + list(at.warning)]
    assert any("Gier verliert" in t or "Gier reicht" in t for t in texts)
    assert any("Beetzahl und Folgenlänge" in t for t in texts)
    assert any("Gängige Fünfjahresfolge" in t for t in texts)


def test_standard_zahlen_in_der_app(monkeypatch):
    """Eigener Lauf mit dem vollen Zeitlimit: das exakte Programm braucht für den Standardgarten länger als die verkürzten Limits der übrigen Tests."""
    monkeypatch.setattr(C, "OPT_TIME_LIMIT", 60.0)
    st.cache_data.clear()
    try:
        a = AppTest.from_file(APP, default_timeout=300)
        a.run()
        assert not a.exception, [str(e) for e in a.exception]
        values = {m.label: m.value for m in a.metric}
    finally:
        st.cache_data.clear()
    assert values["Optimum"] in ("406.5", "406.6") and values["Gier"] in ("369.3", "369.4")  # 406,55 und 369,35 auf eine Stelle (Rundung der letzten Bits offen)
    assert values["Bester Dauerertrag je Jahr (Karp)"] == "8.390" and values["Länge des besten Zyklus"] == "5 Jahre"


def test_handbeispiel_zeigt_den_exakten_bruch_und_reagiert():
    a = AppTest.from_file(APP, default_timeout=300)
    a.run()
    assert next(m for m in a.metric if m.label == "Gesamtertrag beider Beete").delta == "= 204/5"  # beide Beete WHN
    a.selectbox(key="hand_bed2").set_value("HNW").run()
    assert next(m for m in a.metric if m.label == "Gesamtertrag beider Beete").delta == "= 1049/20"


def test_pdf_knopf_ist_da(at):
    assert any("download" in str(type(el)).lower() for el in at.main)


def test_annahmentext_der_app_steht_in_der_readme():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert TX.ASSUMPTIONS_MARKDOWN.strip() in readme
