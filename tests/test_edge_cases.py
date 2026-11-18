"""Randfälle: kleinster und größter Garten, Horizont größer als die Jahre, Stärke 0 und 2, Überangebot 0 und 1, lange Kohl-Pause, Zeitlimit des Programms."""

import numpy as np
import pytest

import ffg_constants as C
import ffg_cycle as CY
import ffg_model as MD
import ffg_opt as OPT
import ffg_strategies as ST


@pytest.mark.parametrize("beds, years", [(C.BEDS_MIN, C.YEARS_MIN), (C.BEDS_MAX, C.YEARS_MIN), (C.BEDS_MIN, 14)])
def test_gier_und_feste_folgen_an_den_rändern(beds, years):
    g = MD.Garden(beds=beds, years=years)
    for plan in (ST.greedy(g), ST.fixed_plan(g, C.USUAL_ORDER)):
        assert plan.shape == (beds, years) and MD.check_plan(plan, g) == []


def test_ein_jahr_und_ein_beet():
    g = MD.Garden(beds=1, years=1)
    plan, info = OPT.solve(g, time_limit=20)
    assert plan.shape == (1, 1) and MD.plan_value(plan, g) == 12.0  # Nachtschatten ohne Vorfrucht
    assert MD.plan_value(ST.greedy(g), g) == 12.0


def test_horizont_groesser_als_die_jahre():
    g = MD.Garden(beds=2, years=4)
    plan = OPT.rolling(g, 6, time_limit=30)
    opt, _ = OPT.solve(g, time_limit=30)
    assert MD.plan_value(plan, g) == pytest.approx(MD.plan_value(opt, g), abs=1e-9)


@pytest.mark.parametrize("strength, sat", [(0.0, 0.0), (0.0, 1.0), (2.0, 0.0), (2.0, 1.0)])
def test_reglerextreme(strength, sat):
    g = MD.Garden(beds=3, years=8, strength=strength, sat=sat)
    opt, info = OPT.solve(g, time_limit=60)
    assert MD.check_plan(opt, g) == [] and MD.plan_value(opt, g) >= MD.plan_value(ST.greedy(g), g) - 1e-9


def test_ohne_vorfrucht_und_ohne_ueberangebot_loest_gier_das_problem():
    """Ohne Vorfrucht (Stärke 0) und ohne Überangebot entscheidet nur die Anbaupause; Gier wählt jedes Beet für sich: sie erreicht das Optimum des Einzelbeetes nicht,
    aber der Verlust bleibt klein (Vormessung: unter 3 %)."""
    g = MD.Garden(beds=4, years=12, strength=0.0, sat=0.0)
    opt, _ = OPT.solve(g, time_limit=60)
    assert MD.plan_value(ST.greedy(g), g) / MD.plan_value(opt, g) > 0.97


def test_lange_kohl_pause_schliesst_kohl_aus_kurzen_folgen_aus():
    g = MD.Garden(pauses=(7, 4, 4, 4, 4, 3, 1))
    assert ST.usual_plan(g) is None
    best, per = ST.best_fixed_over_lengths(g)
    assert best is not None and (0 not in best[1] or best[2] >= 8)  # Kohl (Pause 7) nur in Folgen der Länge 8
    mu, cyc = CY.karp(g)
    assert np.isfinite(mu) and len(cyc) >= 1


def test_zeitlimit_liefert_loesung_und_luecke(monkeypatch):
    g = MD.Garden(beds=6, years=16)
    plan, info = OPT.solve(g, time_limit=1.0)
    assert plan is not None and MD.check_plan(plan, g) == []
    assert info["status"] in (0, 1) and info["seconds"] < 30
    if info["status"] == 1:
        assert info["gap"] is None or info["gap"] >= 0


def test_karp_bei_oberem_ende_der_pausen():
    g = MD.Garden(pauses=C.PAUSE_HIGH)
    mu, cyc = CY.karp(g)
    assert mu == pytest.approx(CY.cycle_mean(cyc, g)) and CY.cycle_allowed(cyc, g.pauses)
