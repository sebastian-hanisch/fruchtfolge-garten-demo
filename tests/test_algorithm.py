"""Kern gegen Handrechnung: jede Einheit an der Mini-Instanz (Nachtschatten N 12, Wurzelgemüse W 7, Hülsenfrucht H 5, Anbaupause 2, Überangebot 1/2).
Die Brüche stehen in ffg_hand.py; die vektorisierte Fassung der App muss sie treffen."""

from fractions import Fraction as F

import numpy as np
import pytest
from conftest import hand_garden

import ffg_constants as C
import ffg_cycle as CY
import ffg_hand as H
import ffg_model as MD
import ffg_strategies as ST

N, W, HUE = 1, 3, 5  # Indizes: Nachtschatten, Wurzelgemüse, Hülsenfrucht
LETTER = {"N": N, "W": W, "H": HUE}


def test_vorfrucht_faktoren_der_grundannahme():
    m = MD.vorfrucht_matrix(1.0)
    assert m[0, 1] == 0.8 and m[3, 0] == 0.95 and m[5, 0] == 1.2 and m[6, 0] == 1.3  # Starkzehrer nach stark / mittel / Hülsenfrucht / Gründüngung
    assert m[0, 3] == 0.95 and m[3, 4] == 1.0 and m[5, 3] == 1.1 and m[6, 3] == 1.15  # Mittelzehrer
    assert (m[:, 5] == 1.0).all() and (m[:, 6] == 1.0).all()  # Hülsenfrucht und Gründüngung hängen nicht von der Vorfrucht ab


def test_staerke_skaliert_den_abstand_zu_eins():
    assert (MD.vorfrucht_matrix(0.0) == 1.0).all()
    assert MD.vorfrucht_matrix(2.0)[5, 0] == pytest.approx(1 + 2 * 0.2)
    assert MD.vorfrucht_matrix(0.5)[0, 1] == pytest.approx(1 - 0.5 * 0.2)


@pytest.mark.parametrize("letters", ["".join(s) for s in H.all_sequences()])
def test_ein_beet_wie_von_hand(letters):
    g = hand_garden(1, 3)
    plan = np.array([[LETTER[c] for c in letters]])
    assert MD.plan_value(plan, g) == pytest.approx(float(H.bed_value(tuple(letters))), abs=1e-12)


def test_alle_36_beetpaare_wie_von_hand():
    g = hand_garden(2, 3)
    for a in H.all_sequences():
        for b in H.all_sequences():
            plan = np.array([[LETTER[c] for c in a], [LETTER[c] for c in b]])
            assert MD.plan_value(plan, g) == pytest.approx(float(H.total_value((a, b))), abs=1e-12)


def test_handwerte():
    assert H.bed_value(tuple("WHN")) == F(132, 5)  # 7 + 5 + 12 * 6/5
    assert H.bed_value(tuple("HNW")) == F(521, 20)  # 5 + 12 * 6/5 + 7 * 19/20
    assert H.best_single() == tuple("WHN")
    assert H.total_value((tuple("WHN"), tuple("WHN"))) == F(204, 5)  # 52,8 minus Überangebot 3,5 + 2,5 + 6
    value, a, b = H.best_pair()
    assert value == F(1049, 20) and {"".join(a), "".join(b)} == {"WHN", "HNW"}


def test_ueberangebot_abzug_und_aufteilung():
    g = hand_garden(2, 3)
    plan = np.array([[LETTER[c] for c in "WHN"]] * 2)
    total, gross, over = MD.plan_value(plan, g, parts=True)
    assert over == pytest.approx(3.5 + 2.5 + 6.0) and gross - over == pytest.approx(total)


def test_jahresertrag_summiert_zum_gesamtertrag(garden):
    plan = ST.greedy(garden)
    assert MD.yearly_value(plan, garden).sum() == pytest.approx(MD.plan_value(plan, garden))


def test_pruefer_findet_verstoesse_gegen_die_anbaupause(garden):
    plan = np.zeros((1, 6), dtype=int)  # Kohl in jedem Jahr
    plan = np.tile(plan, (garden.beds, 1))
    problems = MD.check_plan(plan, MD.Garden(beds=garden.beds, years=6))
    assert len(problems) == garden.beds * 5  # ab Jahr 2 auf jedem Beet verboten
    gruen = np.full((garden.beds, 6), C.GRUEN)
    assert MD.check_plan(gruen, MD.Garden(beds=garden.beds, years=6)) == []  # Gründüngung hat keine Pause


def test_pruefer_kennt_den_rand_der_pause():
    g = MD.Garden(beds=1, years=8)  # Kohl 4 Jahre ohne Kohl dazwischen: Standjahre 1 und 6 erlaubt, 1 und 5 nicht
    ok = np.array([[0, 1, 2, 3, 4, 0, 5, 6]])
    bad = np.array([[0, 1, 2, 3, 0, 5, 6, 4]])
    assert MD.check_plan(ok, g) == [] and len(MD.check_plan(bad, g)) == 1


def test_gier_ist_zulaessig_und_nimmt_im_ersten_jahr_den_besten(garden):
    plan = ST.greedy(garden)
    assert MD.check_plan(plan, garden) == []
    assert plan[0, 0] == 1  # Nachtschatten hat den größten Basisertrag; das zweite Beet weicht wegen des Überangebots aus
    assert plan[1, 0] != 1 and (plan[:, 0] == 1).sum() == 1


def test_feste_folge_verschiebt_die_beete(garden):
    plan = ST.fixed_plan(garden, (1, 0, 3, 5))
    assert plan.shape == (garden.beds, garden.years)
    assert list(plan[0, :4]) == [1, 0, 3, 5] and list(plan[1, :4]) == [0, 3, 5, 1] and list(plan[2, :3]) == [3, 5, 1]


def test_folge_nur_erlaubt_wenn_pause_kuerzer_als_die_folge():
    assert ST.sequence_allowed(C.USUAL_ORDER, C.PAUSE_LOW) and not ST.sequence_allowed(C.USUAL_ORDER, C.PAUSE_HIGH)  # Kohl 5 braucht sechs Jahre
    assert not ST.sequence_allowed((0, 1, 3, 5), C.PAUSE_LOW)  # vier Jahre Folge lassen nur drei freie Jahre, Kohl braucht vier
    assert ST.sequence_allowed((6, 6, 6), C.PAUSE_LOW)  # Gründüngung hat keine Pause


def test_gaengige_folge_nicht_zulaessig_bei_langer_kohl_pause():
    assert ST.usual_plan(MD.Garden(pauses=(5, 4, 4, 4, 4, 3, 1))) is None


def test_beste_feste_folge_der_laenge_fuenf(garden):
    value, seq = ST.best_fixed(garden, 5)
    assert seq == (5, 1, 3, 0, 2)  # Hülsenfrucht, Nachtschatten, Wurzelgemüse, Kohl, Kürbis
    assert value == pytest.approx(MD.plan_value(ST.fixed_plan(garden, seq), garden))
    assert ST.best_fixed(garden, 4) == (None, None) and ST.best_fixed(garden, 3) == (None, None)  # Folgen unter fünf Jahren unterschreiten die Pausen


def test_karp_dauerertrag_von_hand(garden):
    # Wurzel nach Kürbis 7 * 0,95, Kohl nach Wurzel 10 * 0,95, Hülsenfrucht 5, Nachtschatten nach Hülsenfrucht 12 * 1,2, Kürbis nach Nachtschatten 8 * 0,8:
    # (6,65 + 9,5 + 5 + 14,4 + 6,4) / 5
    expected = (6.65 + 9.5 + 5 + 14.4 + 6.4) / 5
    assert CY.cycle_mean([3, 0, 5, 1, 2], garden) == pytest.approx(expected)
    mu, cyc = CY.karp(garden)
    assert mu == pytest.approx(expected) and CY.cycle_mean(cyc, garden) == pytest.approx(mu) and len(cyc) == 5


def test_zyklus_zulaessigkeit_zyklisch(garden):
    assert CY.cycle_allowed([0, 5, 1, 3, 2], garden.pauses)
    assert not CY.cycle_allowed([0, 5, 1, 3], garden.pauses)  # Kohl kehrt nach drei freien Jahren wieder, gefordert sind vier
    assert not CY.cycle_allowed([0, 5, 1, 3, 0, 2], garden.pauses)  # Kohl nach drei freien Jahren innerhalb des Zyklus (und nach einem über die Grenze)
