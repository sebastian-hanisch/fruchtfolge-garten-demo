"""Die Zahlen der README („Befunde“) werden hier nachgerechnet. Neu gerechnete Zahlen werden als Band verglichen (Plattformen können Gleichstände verschieden auflösen,
DEMO-PLAYBOOK §5); das vorgerechnete Raster (data/raster.csv) wird exakt gelesen. Die Zahlen der Vormessung (fruchtfolge-planung/) stehen im Orakeltest; hier stehen die Zahlen
dieses Codes (Anbaupause = Jahre ohne die Familie, Zwiebel zählt als Mittelzehrer, die Pausen folgen dem unteren Ende des Merkblatts). Laufzeiten und Lücken am Zeitlimit
stehen nur im README-Text, nicht hier."""

import pytest

import ffg_constants as C
import ffg_cycle as CY
import ffg_grid as G
import ffg_hand as H
import ffg_model as MD
import ffg_opt as OPT
import ffg_strategies as ST


@pytest.fixture(scope="module")
def default():
    g = MD.Garden()
    opt, info = OPT.solve(g, time_limit=60)
    return g, MD.plan_value(opt, g), info


def _pct(v, opt):
    return 100.0 * (v / opt - 1.0)


# ----------------------------------------------------------------------------------------------------------- Standardgarten
def test_standardgarten_optimum_gier_und_gaengige_folge(default):
    g, opt, info = default
    assert info["status"] == 0 and opt == pytest.approx(406.55, abs=0.01)
    greedy = MD.plan_value(ST.greedy(g), g)
    usual = MD.plan_value(ST.usual_plan(g), g)
    assert greedy == pytest.approx(369.35, abs=0.01) and _pct(greedy, opt) == pytest.approx(-9.15, abs=0.05)
    assert usual == pytest.approx(381.05, abs=0.01) and _pct(usual, opt) == pytest.approx(-6.27, abs=0.05)


def test_merkblatt_beispielfolge_nachgebaut_liegt_weit_zurueck(default):
    g, opt, _ = default
    v = MD.plan_value(ST.fixed_plan(g, (0, 4, 3, 5, 6)), g)  # Kohl, Zwiebel, Wurzelgemüse, Hülsenfrucht, Gründüngung
    assert MD.check_plan(ST.fixed_plan(g, (0, 4, 3, 5, 6)), g) == []
    assert v == pytest.approx(291.3, abs=0.01) and _pct(v, opt) == pytest.approx(-28.35, abs=0.05)


def test_standardgarten_beste_feste_folgen(default):
    g, opt, _ = default
    best, per = ST.best_fixed_over_lengths(g)
    assert best[2] == 5 and best[1] == (5, 1, 3, 0, 2)  # Hülsenfrucht, Nachtschatten, Wurzelgemüse, Kohl, Kürbis
    assert best[0] == pytest.approx(406.55, abs=0.01) and _pct(best[0], opt) == pytest.approx(0.0, abs=0.01)  # gleich dem Optimum
    assert _pct(per[6][0], opt) == pytest.approx(-3.49, abs=0.05) and _pct(per[7][0], opt) == pytest.approx(-8.56, abs=0.05)
    assert 3 not in per and 4 not in per  # Folgen unter fünf Jahren unterschreiten die Anbaupausen


def test_standardgarten_rollierend(default):
    g, opt, _ = default
    expected = {1: -9.15, 2: -0.95, 3: -1.34, 4: -2.35, 5: -1.59, 6: -1.43}
    for h, e in expected.items():
        assert _pct(MD.plan_value(OPT.rolling(g, h, time_limit=30), g), opt) == pytest.approx(e, abs=0.05), h
    assert MD.plan_value(OPT.rolling(g, 1, time_limit=30), g) == pytest.approx(MD.plan_value(ST.greedy(g), g))  # ein Jahr = Gier


def test_standardgarten_dauerzyklus_und_dp(default):
    g, _, _ = default
    mu, cyc = CY.karp(g)
    assert mu == pytest.approx(8.39, abs=1e-9) and len(cyc) == 5 and set(C.FAM[f] for f in cyc) == {"Kohl", "Hülsenfrucht", "Nachtschatten", "Kürbis", "Wurzelgemüse"}
    assert CY.cycle_mean(list(C.USUAL_ORDER), g) == pytest.approx(8.01, abs=1e-9)
    assert 100 * (8.01 / mu - 1) == pytest.approx(-4.53, abs=0.05)
    per = CY.best_cycles(g, 7)
    assert per[5][0] == pytest.approx(8.39) and per[6][0] == pytest.approx(8.1417, abs=0.0005) and per[7][0] == pytest.approx(7.5571, abs=0.0005)
    assert max(per[L][0] for L in (2, 3, 4)) == pytest.approx(1.25)  # unter fünf Jahren hilft nur Gründüngung
    d = {T: CY.dp_single(g, T) / T for T in (24, 96, 480)}
    assert d[24] == pytest.approx(8.504, abs=0.0005) and d[96] == pytest.approx(8.428, abs=0.0005) and d[480] == pytest.approx(8.394, abs=0.0005)
    assert d[24] > d[96] > d[480] > mu - 1e-9  # nähert sich von oben


def test_zyklus_laenge_bei_anderen_reglerwerten():
    lens = {}
    for key, (pause_set, kohl, strength) in {"unten3": (C.PAUSE_LOWER, 3, 1.0), "unten4": (C.PAUSE_LOWER, 4, 1.0), "unten5": (C.PAUSE_LOWER, 5, 1.0), "unten6": (C.PAUSE_LOWER, 6, 1.0),
                                              "unten7": (C.PAUSE_LOWER, 7, 1.0), "oben7": (C.PAUSE_UPPER, 7, 0.25)}.items():
        g = MD.garden_from_settings(4, 12, strength, 0.5, pause_set, kohl)
        mu, cyc = CY.karp(g)
        lens[key] = (len(cyc), mu)
    assert [lens[k][0] for k in ("unten3", "unten4", "unten5", "unten6", "unten7")] == [5, 5, 15, 15, 10]
    assert lens["oben7"][0] == 75 and lens["oben7"][1] == pytest.approx(7.6223, abs=0.0005)


def test_oberes_ende_der_pausen():
    g = MD.garden_from_settings(4, 12, 1.0, 0.5, C.PAUSE_UPPER, 5)  # Kohl 5, Nachtschatten 4, Kürbis 5, Wurzelgemüse 5, Zwiebel 4, Hülsenfrucht 4
    assert g.pauses == (5, 4, 5, 5, 4, 4, 1)
    mu, cyc = CY.karp(g)
    assert mu == pytest.approx(8.1625, abs=0.0005) and len(cyc) == 20
    assert ST.usual_plan(g) is None
    opt, info = OPT.solve(g, time_limit=60)
    ov = MD.plan_value(opt, g)
    assert info["status"] == 0 and ov == pytest.approx(401.05, abs=0.01)
    assert _pct(MD.plan_value(ST.greedy(g), g), ov) == pytest.approx(-12.3, abs=0.05)
    best, per = ST.best_fixed_over_lengths(g)
    assert best[2] == 6 and best[1] == (3, 0, 4, 2, 5, 1)  # Wurzelgemüse, Kohl, Zwiebel, Kürbis, Hülsenfrucht, Nachtschatten
    assert _pct(best[0], ov) == pytest.approx(-2.17, abs=0.05) and _pct(per[7][0], ov) == pytest.approx(-7.31, abs=0.05)


def test_kohl_pause_sieben_jahre():
    g = MD.Garden(pauses=(7, 4, 4, 4, 4, 3, 1))
    mu, cyc = CY.karp(g)
    assert mu == pytest.approx(8.16, abs=0.001) and len(cyc) == 10


# ----------------------------------------------------------------------------------------------------------- Raster
def _cell(beds, strength, sat=0.5):
    r = G.lookup(G.load(), beds, strength, sat)
    assert r is not None
    return r


def test_raster_ist_vollstaendig_und_bis_auf_eine_zelle_optimal_geloest():
    grid = G.load()
    assert len(grid) == len(C.GRID_BEDS) * len(C.GRID_STRENGTH) + 4 == 29
    assert [r for r in grid if r["status"] != 0] == [r for r in grid if r["beds"] == 6 and r["strength"] == 1.5 and r["sat"] == 0.5]


def test_raster_gier_je_staerke():
    ranges = {0.0: (-7.75, -0.93), 0.5: (-9.64, -0.34), 1.0: (-12.70, -4.36), 1.5: (-16.65, -9.12), 2.0: (-21.01, -19.05)}
    for s, (lo, hi) in ranges.items():
        vals = [_cell(b, s)["gier"] for b in C.GRID_BEDS]
        assert min(vals) == pytest.approx(lo, abs=0.006) and max(vals) == pytest.approx(hi, abs=0.006), s
    assert [_cell(4, s)["gier"] for s in C.GRID_STRENGTH] == pytest.approx([-3.12, -4.87, -9.15, -14.20, -19.06], abs=0.006)


def test_raster_gaengige_folge_je_staerke_bei_vier_beeten():
    assert [_cell(4, s)["usual"] for s in C.GRID_STRENGTH] == pytest.approx([-8.15, -6.08, -6.27, -7.36, -11.55], abs=0.006)


def test_raster_beetzahl_gegen_folgenlaenge():
    for s in C.GRID_STRENGTH:
        for beds in C.GRID_BEDS:
            assert _cell(beds, s)["best_len"] == (6 if beds == 6 else 5), (beds, s)
            assert _cell(beds, s)["best_fixed"] >= -1.65 - 0.006
    assert min(_cell(b, s)["best_fixed"] for b in C.GRID_BEDS for s in C.GRID_STRENGTH) == pytest.approx(-1.65, abs=0.006)
    # falsche Länge kostet
    assert _cell(6, 1.0)["fixed5"] == pytest.approx(-4.97, abs=0.006)
    assert _cell(4, 1.0)["fixed6"] == pytest.approx(-3.49, abs=0.006) and _cell(4, 1.0)["fixed7"] == pytest.approx(-8.56, abs=0.006)


def test_raster_ueberangebot_bei_vier_und_fuenf_beeten():
    for beds, gier, fixed, usual in ((4, -5.37, -2.55, -8.66), (5, -5.37, -3.46, -7.85)):
        r = _cell(beds, 1.0, 0.0)
        assert r["gier"] == pytest.approx(gier, abs=0.006) and r["best_fixed"] == pytest.approx(fixed, abs=0.006) and r["best_len"] == 5
        assert r["usual"] == pytest.approx(usual, abs=0.006)
    r4 = _cell(4, 1.0, 1.0)
    assert r4["optimum"] == pytest.approx(406.55, abs=0.006) and r4["gier"] == pytest.approx(-10.48, abs=0.006) and r4["best_fixed"] == pytest.approx(0.0, abs=0.006)
    r5 = _cell(5, 1.0, 1.0)
    assert r5["gier"] == pytest.approx(-15.36, abs=0.006) and r5["usual"] == pytest.approx(-4.78, abs=0.006) and r5["fixed5"] == pytest.approx(-0.24, abs=0.006)


def test_ohne_ueberangebot_doppelt_das_optimum_dieselbe_familie_in_jedem_jahr():
    import numpy as np

    for beds in (4, 5):
        g = MD.Garden(beds=beds, sat=0.0)
        plan, info = OPT.solve(g, time_limit=60)
        assert info["status"] == 0
        assert all((np.bincount(plan[:, t], minlength=C.NF) > 1).any() for t in range(g.years))


def test_preset_texte_nennen_zahlen_aus_dem_raster():
    assert "3,12 %" in C.PRESET_HELP["Ohne Vorfrucht-Wirkung"] and _cell(4, 0.0)["gier"] == pytest.approx(-3.12, abs=0.006)
    assert "0,24 %" in C.PRESET_HELP["Fünf Beete"] and "12,70 %" in C.PRESET_HELP["Fünf Beete"]
    assert _cell(5, 1.0)["best_fixed"] == pytest.approx(-0.24, abs=0.006) and _cell(5, 1.0)["gier"] == pytest.approx(-12.70, abs=0.006)
    assert "4,97 %" in C.PRESET_HELP["Sechs Beete"] and _cell(6, 1.0)["fixed5"] == pytest.approx(-4.97, abs=0.006)


def test_raster_stichprobe_neu_gerechnet():
    """Zwei Zellen des Rasters werden live nachgerechnet (Band), damit die CSV nicht von der Rechnung abweicht."""
    for beds, strength in ((4, 2.0), (5, 0.5)):
        c = G.cell(beds, strength, 0.5, time_limit=60)
        ref = _cell(beds, strength)
        assert c["optimum"] == pytest.approx(ref["optimum"], abs=0.01) and c["gier"] == pytest.approx(ref["gier"], abs=0.02) and c["best_len"] == ref["best_len"]


# ----------------------------------------------------------------------------------------------------------- Handbeispiel
def test_handbeispiel_zahlen_der_readme():
    from fractions import Fraction as F

    assert H.bed_value(tuple("WHN")) == F(132, 5) and H.best_single() == tuple("WHN")
    value, a, b = H.best_pair()
    assert value == F(1049, 20) and {"".join(a), "".join(b)} == {"WHN", "HNW"}
    assert H.total_value((tuple("WHN"), tuple("WHN"))) == F(204, 5) and H.total_value((tuple("WHN"), tuple("NWH"))) == F(1001, 20)
