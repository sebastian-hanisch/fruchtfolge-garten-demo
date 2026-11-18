"""Exaktes Programm (gemischt-ganzzahlig, HiGHS über scipy): optimaler Plan über alle Beete und Jahre.

Variablen: y[b,t,f] binär (Familie f auf Beet b im Jahr t), z[b,t,p,f] stetig (Übergang p -> f, Fluss), e[t,f] >= 0 (Überangebot).
Nebenbedingungen: genau eine Familie je Beet und Jahr; Übergangsfluss (Summe über p von z = y_jetzt, Summe über f von z = y_vorher); Anbaupause als Fenster
aus `pause + 1` aufeinanderfolgenden Jahren (höchstens ein Stand, also mindestens `pause` Jahre ohne die Familie; auch Fenster, die in die Vorgeschichte hineinragen, für die rollierende Strategie); e >= Beete mit Familie f - 1."""

import time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

import ffg_constants as C
import ffg_model as MD


def solve(g, years=None, prev=None, hist=None, time_limit=None):
    """Optimaler Plan. years: Horizont (Standard: g.years). prev: Familie des Vorjahres je Beet (oder None), hist: Liste je Beet der Familien der Vorjahre
    (zuletzt gestandene zuletzt), nur für Anbaupause-Fenster. Rückgabe (Plan (Beete, years), info mit Status, Lücke in %, Sekunden, Wert)."""
    T = g.years if years is None else int(years)
    B = g.beds
    NF = C.NF
    M, BASE, SAT = g.M, g.BASE, g.SAT
    limit = C.OPT_TIME_LIMIT if time_limit is None else time_limit
    t0 = time.time()
    iy, n = {}, 0
    for b in range(B):
        for t in range(T):
            for f in range(NF):
                iy[(b, t, f)] = n
                n += 1
    ny = n
    iz = {}
    for b in range(B):
        for t in range(1 if prev is None else 0, T):
            for p in range(NF):
                for f in range(NF):
                    iz[(b, t, p, f)] = n
                    n += 1
    ie = {}
    for t in range(T):
        for f in range(NF):
            ie[(t, f)] = n
            n += 1
    c = np.zeros(n)
    for (b, t, f), i in iy.items():
        if t == 0 and prev is None:
            c[i] = -BASE[f]
    for (b, t, p, f), i in iz.items():
        c[i] = -BASE[f] * M[p, f]
    for (t, f), i in ie.items():
        c[i] = SAT[f]
    rows, cols, vals, lo, hi = [], [], [], [], []
    r = 0

    def add(coefs, l, u):
        nonlocal r
        for i, v in coefs.items():
            rows.append(r)
            cols.append(i)
            vals.append(v)
        lo.append(l)
        hi.append(u)
        r += 1

    for b in range(B):
        for t in range(T):
            add({iy[(b, t, f)]: 1.0 for f in range(NF)}, 1, 1)
            if t == 0 and prev is None:
                continue
            for f in range(NF):
                coefs = {iz[(b, t, p, f)]: 1.0 for p in range(NF)}
                coefs[iy[(b, t, f)]] = -1.0
                add(coefs, 0, 0)
            if t >= 1:
                for p in range(NF):
                    coefs = {iz[(b, t, p, f)]: 1.0 for f in range(NF)}
                    coefs[iy[(b, t - 1, p)]] = -1.0
                    add(coefs, 0, 0)
            else:
                for p in range(NF):
                    coefs = {iz[(b, 0, p, f)]: 1.0 for f in range(NF)}
                    add(coefs, 1 if prev[b] == p else 0, 1 if prev[b] == p else 0)
        for f in range(NF):
            if f == C.GRUEN:
                continue
            k = g.pauses[f]
            for s in range(-k, T):
                win = [iy[(b, yr, f)] for yr in range(max(s, 0), min(T, s + k + 1))]
                past = 0
                if hist is not None:
                    past = sum(1 for yr in range(s, 0) if -yr <= len(hist[b]) and hist[b][yr] == f)
                if win and len(win) + past > 1:
                    add({i: 1.0 for i in win}, -np.inf, max(0, 1 - past))
    for t in range(T):
        for f in range(NF):
            coefs = {iy[(b, t, f)]: 1.0 for b in range(B)}
            coefs[ie[(t, f)]] = -1.0
            add(coefs, -np.inf, 1)
    A = coo_matrix((vals, (rows, cols)), shape=(r, n)).tocsr()
    integrality = np.zeros(n)
    integrality[:ny] = 1
    ub = np.ones(n)
    ub[ny:] = np.inf
    res = milp(c, constraints=LinearConstraint(A, np.array(lo), np.array(hi)), integrality=integrality,
               bounds=Bounds(np.zeros(n), ub), options={"time_limit": float(limit), "mip_rel_gap": 1e-6, "presolve": True})
    if res.x is None:
        return None, dict(status=res.status, gap=None, seconds=time.time() - t0, value=None)
    y = np.round(res.x[:ny]).reshape(B, T, NF)
    plan = y.argmax(axis=2)
    gap = getattr(res, "mip_gap", None)
    info = dict(status=int(res.status), gap=None if gap is None else 100.0 * float(gap), seconds=time.time() - t0)
    return plan, info


def rolling(g, h, time_limit=None):
    """Rollierender Horizont: h Jahre vorausplanen (mit Vorfrucht und Anbaupause-Vorgeschichte), das erste Jahr festschreiben."""
    limit = C.ROLL_TIME_LIMIT if time_limit is None else time_limit
    B, T = g.beds, g.years
    plan = np.zeros((B, T), dtype=int)
    for t in range(T):
        hh = min(int(h), T - t)
        prev = plan[:, t - 1] if t > 0 else None
        hist = [list(plan[b, :t]) for b in range(B)]
        p, _ = solve(g, years=hh, prev=prev, hist=hist, time_limit=limit)
        plan[:, t] = p[:, 0]
    return plan
