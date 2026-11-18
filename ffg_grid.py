"""Referenzraster „Beetzahl x Vorfrucht-Stärke": Abstand von Gier, gängiger Folge und fester Folge zum Optimum (12 Jahre).

Vorgerechnet (python ffg_grid.py), weil jede Zelle ein gemischt-ganzzahliges Programm löst (Größenordnung Sekunden bis eine Minute je Zelle).
Feste Annahmen: Anbaupausen unteres Ende des Merkblatts (Kohl 4, Rückkehr frühestens nach vier freien Jahren), Überangebot 0,5 (zusätzlich 0 und 1,0 bei 4 und 5 Beeten, Stärke 1), 12 Jahre.
Abstand in Prozent des Optimums (negativ = schlechter als das Optimum)."""

import csv
import os

import ffg_constants as C
import ffg_model as MD
import ffg_opt as OPT
import ffg_strategies as ST

GRID_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "raster.csv")
FIELDS = ("beds", "strength", "sat", "optimum", "status", "gier", "usual", "fixed5", "fixed6", "fixed7", "best_fixed", "best_len")
FIXED_LENGTHS = (3, 4, 5, 6, 7)


def cell(beds, strength, sat, time_limit=60.0):
    g = MD.Garden(beds=beds, years=C.GRID_YEARS, strength=strength, sat=sat)
    plan, info = OPT.solve(g, time_limit=time_limit)
    opt = MD.plan_value(plan, g)
    pc = lambda v: None if v is None else round(100.0 * (v / opt - 1.0), 2)
    usual = ST.usual_plan(g)
    per = {}
    for L in FIXED_LENGTHS:
        v, s = ST.best_fixed(g, L)
        per[L] = v
    ok = {L: v for L, v in per.items() if v is not None}
    best_len = max(ok, key=ok.get)
    return dict(
        beds=beds, strength=strength, sat=sat, optimum=round(opt, 2), status=info["status"], gier=pc(MD.plan_value(ST.greedy(g), g)),
        usual=pc(MD.plan_value(usual, g)) if usual is not None else "", fixed5=pc(per[5]), fixed6=pc(per[6]), fixed7=pc(per[7]),
        best_fixed=pc(ok[best_len]), best_len=best_len,
    )


def build(path=GRID_PATH, verbose=True):
    rows = []
    for strength in C.GRID_STRENGTH:
        for beds in C.GRID_BEDS:
            rows.append(cell(beds, strength, C.DEFAULT_SAT))
            if verbose:
                print(rows[-1], flush=True)
    for sat in (0.0, 1.0):
        for beds in (4, 5):
            rows.append(cell(beds, 1.0, sat))
            if verbose:
                print(rows[-1], flush=True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=FIELDS)
        wr.writeheader()
        wr.writerows(rows)
    return rows


def load(path=GRID_PATH):
    """Raster als Liste von dicts (Zahlen als float, fehlende gängige Folge als None); leere Liste, wenn die Datei fehlt."""
    if not os.path.exists(path):
        return []
    out = []
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            out.append(dict(
                beds=int(r["beds"]), strength=float(r["strength"]), sat=float(r["sat"]), optimum=float(r["optimum"]), status=int(r["status"]),
                gier=float(r["gier"]), usual=float(r["usual"]) if r["usual"] != "" else None, fixed5=float(r["fixed5"]), fixed6=float(r["fixed6"]),
                fixed7=float(r["fixed7"]), best_fixed=float(r["best_fixed"]), best_len=int(r["best_len"]),
            ))
    return out


def lookup(grid, beds, strength, sat=C.DEFAULT_SAT):
    """Zelle des Rasters zu den Reglerwerten (genau passend), sonst None."""
    for r in grid:
        if r["beds"] == beds and abs(r["strength"] - strength) < 1e-9 and abs(r["sat"] - sat) < 1e-9:
            return r
    return None


if __name__ == "__main__":
    build()
