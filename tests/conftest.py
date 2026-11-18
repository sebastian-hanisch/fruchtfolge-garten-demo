"""Gemeinsame Fixtures: Gärten und die Mini-Instanz, an der jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import ffg_constants as C  # noqa: E402
import ffg_model as MD  # noqa: E402

# Annahmen der Vormessung: Fenster von 4 / 3 / 2 / 3 / 3 / 3 aufeinanderfolgenden Jahren mit höchstens einem Stand, das sind nach dem Merkblatt-Maß (Jahre ohne die Familie)
# Anbaupausen 3 / 2 / 1 / 2 / 2 / 2; Zwiebel als Schwachzehrer. Gegenprobe gegen die unabhängige Fassung der Planung.
VORMESSUNG_PAUSES = (3, 2, 1, 2, 2, 2, 1)
VORMESSUNG_ZEHRER = ("stark", "stark", "stark", "mittel", "schwach", "sammler", "sammler")


@pytest.fixture(scope="session")
def garden():
    """Der Standardgarten der App: 4 Beete, 12 Jahre, Stärke 1, Überangebot 0,5, Pausen unteres Ende des Merkblatts."""
    return MD.Garden()


@pytest.fixture(scope="session")
def vormessung_garden():
    return MD.Garden(pauses=VORMESSUNG_PAUSES, zehrer=VORMESSUNG_ZEHRER)


def hand_garden(beds, years):
    """Garten der Mini-Instanz: alle Anbaupausen 2 (jede Familie höchstens einmal in drei Jahren), sonst Standard (Nachtschatten, Wurzelgemüse, Hülsenfrucht tragen die Zahlen 12, 7, 5 und die Faktoren 6/5, 19/20, 11/10)."""
    return MD.Garden(beds=beds, years=years, pauses=(2, 2, 2, 2, 2, 2, 1))


@pytest.fixture(scope="module")
def fast_limits():
    """Für App-Tests: kurze Zeitlimits des Programms, damit ein Lauf der App Sekunden dauert. Modul-Umfang: test_claims.py rechnet mit den echten Limits."""
    mp = pytest.MonkeyPatch()
    mp.setattr(C, "OPT_TIME_LIMIT", 4.0)
    mp.setattr(C, "ROLL_TIME_LIMIT", 2.0)
    yield
    mp.undo()
