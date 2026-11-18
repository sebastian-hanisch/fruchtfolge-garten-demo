"""Orakel-Tests (ORACLE-PLAYBOOK): unabhängige Rechenwege für den Kern.

(A1) Aufzählung aller zulässigen Pläne (zwei Beete, drei Jahre, alle sieben Optionen) gegen das gemischt-ganzzahlige Programm.
(A2) Exakte DP für ein Beet gegen das Programm (6 und 12 Jahre), und gegen die Planungs-Fassung (Vormessung-Annahmen: 55,55 und 110,5).
(B)  Karp gegen Aufzählung zyklischer Folgen und gegen die DP über lange Horizonte.
(C)  Rollierend mit Horizont = Jahre gleich Optimum; Pläne aller Strategien bestehen den unabhängigen Prüfer.
"""

import itertools

import numpy as np
import pytest

import ffg_constants as C
import ffg_cycle as CY
import ffg_model as MD
import ffg_opt as OPT
import ffg_strategies as ST


def _all_bed_sequences(years, pauses):
    """Alle zulässigen Folgen eines Beetes (Anbaupause hart)."""
    out = []
    for seq in itertools.product(range(C.NF), repeat=years):
        ok = True
        for t, f in enumerate(seq):
            if f != C.GRUEN and f in seq[max(0, t - pauses[f]):t]:
                ok = False
                break
        if ok:
            out.append(seq)
    return out


# ------------------------------------------------------------------------------------------------------------------ (A1)
def test_a1_aufzaehlung_gleich_programm_zwei_beete_drei_jahre():
    g = MD.Garden(beds=2, years=3)
    seqs = _all_bed_sequences(3, g.pauses)
    best = max(MD.plan_value(np.array([a, b]), g) for a in seqs for b in seqs)
    plan, info = OPT.solve(g, time_limit=60)
    assert info["status"] == 0 and MD.plan_value(plan, g) == pytest.approx(best, abs=1e-9)
    assert MD.check_plan(plan, g) == []
    assert ST.best_fixed_over_lengths(g, (3, 4))[0] is None  # Folgen unter fünf Jahren unterschreiten die Pausen: keine feste Folge
    assert MD.plan_value(ST.greedy(g), g) <= best + 1e-9


def test_a1_aufzaehlung_ein_beet_mit_vormessung_annahmen(vormessung_garden):
    g = MD.Garden(beds=1, years=4, pauses=vormessung_garden.pauses, zehrer=vormessung_garden.zehrer)
    seqs = _all_bed_sequences(4, g.pauses)
    best = max(MD.plan_value(np.array([s]), g) for s in seqs)
    plan, info = OPT.solve(g, time_limit=60)
    assert MD.plan_value(plan, g) == pytest.approx(best, abs=1e-9)
    assert CY.dp_single(g, 4) == pytest.approx(best, abs=1e-9)


# ------------------------------------------------------------------------------------------------------------------ (A2)
@pytest.mark.parametrize("years", [6, 12])
def test_a2_dp_gleich_programm_ein_beet(years):
    g = MD.Garden(beds=1, years=years)
    plan, info = OPT.solve(g, time_limit=60)
    assert info["status"] == 0
    assert MD.plan_value(plan, g) == pytest.approx(CY.dp_single(g, years), abs=1e-9)


def test_a2_planungsfassung_der_vormessung(vormessung_garden):
    for years, expected in ((6, 55.55), (12, 110.5)):
        g = MD.Garden(beds=1, years=years, pauses=vormessung_garden.pauses, zehrer=vormessung_garden.zehrer)
        assert CY.dp_single(g, years) == pytest.approx(expected, abs=1e-9)  # Werte der unabhängigen Fassung (ff_plan.py)
        plan, _ = OPT.solve(g, time_limit=60)
        assert MD.plan_value(plan, g) == pytest.approx(expected, abs=1e-9)


def test_a2_vier_beete_optimum_wie_in_der_planung(vormessung_garden):
    plan, info = OPT.solve(vormessung_garden, time_limit=60)
    assert info["status"] == 0 and MD.plan_value(plan, vormessung_garden) == pytest.approx(426.45, abs=1e-9)  # ff_sim.py
    assert MD.plan_value(ST.greedy(vormessung_garden), vormessung_garden) == pytest.approx(382.8, abs=1e-9)
    assert MD.plan_value(ST.fixed_plan(vormessung_garden, (1, 0, 3, 5)), vormessung_garden) == pytest.approx(408.55, abs=1e-9)  # Vierjahresfolge der Vormessung


# ------------------------------------------------------------------------------------------------------------------ (B)
def test_b_karp_gleich_aufzaehlung_und_dp(garden):
    mu, cyc = CY.karp(garden)
    per = CY.best_cycles(garden, 6)
    assert all(v[0] <= mu + 1e-9 for v in per.values())  # kein zyklisches Muster liegt über dem Karp-Wert
    assert per[5][0] == pytest.approx(mu) and CY.cycle_allowed(per[5][1], garden.pauses)
    d480 = CY.dp_single(garden, 480) / 480
    d96 = CY.dp_single(garden, 96) / 96
    assert mu <= d480 <= d96 and d480 - mu < 0.02  # die DP nähert sich von oben dem Dauerertrag


def test_b_karp_vormessung_annahmen(vormessung_garden):
    mu, cyc = CY.karp(vormessung_garden)
    assert mu == pytest.approx(8.908, abs=5e-4) and len(cyc) == 6  # Sechsjahreszyklus mit zwei Nachtschatten und zwei Hülsenfrüchten (Fenster 4/3/2/3/3/3 der Vormessung)
    per = CY.best_cycles(vormessung_garden, 6)
    assert per[6][0] == pytest.approx(mu, abs=1e-9) and per[4][0] == pytest.approx(8.8875, abs=1e-9)


# ------------------------------------------------------------------------------------------------------------------ (C)
def test_c_rollierend_mit_vollem_horizont_ist_das_optimum():
    g = MD.Garden(beds=2, years=5)
    opt, _ = OPT.solve(g, time_limit=60)
    full = OPT.rolling(g, 5, time_limit=60)
    assert MD.plan_value(full, g) == pytest.approx(MD.plan_value(opt, g), abs=1e-9)


def test_c_rollierend_ein_jahr_ist_zulaessig_und_nicht_besser_als_das_optimum():
    g = MD.Garden(beds=3, years=6)
    opt, _ = OPT.solve(g, time_limit=60)
    r1 = OPT.rolling(g, 1, time_limit=60)
    assert MD.check_plan(r1, g) == [] and MD.plan_value(r1, g) <= MD.plan_value(opt, g) + 1e-9


def test_c_alle_strategien_bestehen_den_pruefer():
    g = MD.Garden(beds=3, years=8)
    plans = [ST.greedy(g), ST.fixed_plan(g, C.USUAL_ORDER), OPT.solve(g, time_limit=60)[0], OPT.rolling(g, 2, time_limit=30)]
    best, per = ST.best_fixed_over_lengths(g)
    plans.append(ST.fixed_plan(g, best[1]))
    for p in plans:
        assert MD.check_plan(p, g) == []


def test_c_horizontgrenze_der_anbaupause_wird_beachtet():
    """Die rollierende Planung darf eine Familie nicht zu früh wiederholen, auch wenn die Vorgeschichte vor dem Horizont liegt (Fehler der Vormessung)."""
    g = MD.Garden(beds=2, years=10)
    for h in (1, 2, 3):
        assert MD.check_plan(OPT.rolling(g, h, time_limit=30), g) == []
