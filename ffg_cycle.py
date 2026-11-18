"""Dauerlösung für ein Einzelbeet: Zyklus mit dem größten mittleren Ertrag (Karp 1978), Gegenprobe durch Aufzählung zyklischer Folgen, exakte DP.

Zustand = (letzte Familie, Alter je Familie = Jahre seit dem letzten Stand, nach oben auf Pause + 1 begrenzt); nur die vom Start erreichbaren Zustände.
Familie f ist zulässig, wenn Alter(f) >= Pause(f) + 1 (mindestens Pause Jahre ohne f dazwischen; Gründüngung immer). Kantengewicht = Basis(f) * Vorfrucht(letzte, f)."""

import numpy as np

import ffg_constants as C

_NEG = -1e18


def build_graph(g):
    """Erreichbare Zustände und Kanten. Rückgabe (Zustände, src, dst, Gewicht, Familie je Kante)."""
    P = [int(x) + 1 for x in g.pauses]   # Mindestalter = Pause + 1 (Pause Jahre dazwischen)
    M, BASE = g.M, g.BASE
    NF = C.NF
    start = (-1,) + tuple(P[f] for f in range(NF - 1))
    index = {start: 0}
    states = [start]
    src, dst, w, fam = [], [], [], []
    q = 0
    while q < len(states):
        s = states[q]
        for f in range(NF):
            if f != C.GRUEN and s[1 + f] < P[f]:
                continue
            ages = s[1:]
            nxt = (f,) + tuple(1 if gg == f else min(ages[gg] + 1, P[gg]) for gg in range(NF - 1))
            if nxt not in index:
                index[nxt] = len(states)
                states.append(nxt)
            src.append(q)
            dst.append(index[nxt])
            w.append(BASE[f] * (M[s[0], f] if s[0] >= 0 else 1.0))
            fam.append(f)
        q += 1
    return states, np.array(src), np.array(dst), np.array(w), np.array(fam)


def karp(g):
    """Größter mittlerer Zyklusertrag je Jahr (Karp) und ein Zyklus dazu (Familienfolge). Rückgabe (mu, Zyklus)."""
    states, src, dst, w, fam = build_graph(g)
    V = len(states)
    n = V
    D = np.full((n + 1, V), _NEG)
    D[0, :] = 0.0
    pred = np.full((n + 1, V), -1, dtype=np.int64)
    order = np.arange(len(src))
    for k in range(1, n + 1):
        cand = D[k - 1, src] + w
        best = np.full(V, _NEG)
        np.maximum.at(best, dst, cand)
        D[k] = best
        hit = cand >= best[dst] - 1e-12
        pred[k, dst[hit]] = order[hit]
    mu, vstar = -np.inf, None
    for v in range(V):
        if D[n, v] < -1e17:
            continue
        vals = [(D[n, v] - D[k, v]) / (n - k) for k in range(n) if D[k, v] > -1e17]
        if vals and min(vals) > mu:
            mu, vstar = min(vals), v
    return float(mu), _shortest_best_cycle(V, src, dst, w, fam, float(mu))


def _shortest_best_cycle(V, src, dst, w, fam, mu):
    """Kürzester Zyklus mit dem mittleren Ertrag mu. Bei Gleichstand gibt es mehrere Zyklen mit größtem Mittel (auch aus kürzeren zusammengesetzte); die Länge des von der
    Rückverfolgung gefundenen wäre dann zufällig. Hier: Potentiale p mit p[dst] >= p[src] + w - mu (längster Weg, ohne positiven Zyklus); auf den scharfen Kanten
    (Gleichheit) liegen genau die Zyklen mit Mittel mu; darin der kürzeste Zyklus per Breitensuche."""
    red = w - mu
    p = np.zeros(V)
    for _ in range(V + 1):
        new = p.copy()
        np.maximum.at(new, dst, p[src] + red)
        if np.all(new <= p + 1e-12):
            break
        p = new
    tight = np.flatnonzero(np.abs(p[src] + red - p[dst]) < 1e-9)
    out = {}
    for e in tight:
        out.setdefault(int(src[e]), []).append(int(e))
    best = None
    for v0 in sorted(out):
        prev = {v0: None}
        queue = [v0]
        found = None
        for u in queue:
            for e in out.get(u, ()):
                t = int(dst[e])
                if t == v0:
                    found = (u, e)
                    break
                if t not in prev:
                    prev[t] = (u, e)
                    queue.append(t)
            if found:
                break
        if found is None:
            continue
        u, e = found
        edges = [e]
        while prev[u] is not None:
            u, e2 = prev[u]
            edges.append(e2)
        edges.reverse()
        if best is None or len(edges) < len(best):
            best = edges
    return [int(fam[e]) for e in best]


def cycle_mean(seq, g):
    """Mittlerer Ertrag je Jahr einer zyklischen Folge (Familien dürfen sich wiederholen)."""
    M, BASE = g.M, g.BASE
    L = len(seq)
    return float(np.mean([BASE[f] * M[seq[i - 1], f] for i, f in enumerate(seq)]))


def cycle_allowed(seq, pauses):
    """Zyklisch zulässig: dieselbe Familie nicht innerhalb von pause Jahren davor (auch über die Zyklusgrenze, auch bei kurzen Zyklen)."""
    L = len(seq)
    for i, f in enumerate(seq):
        if f == C.GRUEN:
            continue
        for j in range(1, pauses[f] + 1):
            if seq[(i - j) % L] == f:
                return False
    return True


def best_cycles(g, max_len=7):
    """Beste zyklische Folge je Länge 2..max_len (Wiederholungen erlaubt) durch Rückverfolgung mit Pausenprüfung. Rückgabe {Länge: (Mittel, Folge)}."""
    M, BASE = g.M, g.BASE
    P = g.pauses
    out = {}
    for L in range(2, max_len + 1):
        best = [-1e18, None]
        seq = []

        def rec():
            i = len(seq)
            if i == L:
                if cycle_allowed(seq, P):
                    v = cycle_mean(seq, g)
                    if v > best[0] + 1e-12:
                        best[0], best[1] = v, tuple(seq)
                return
            for f in range(C.NF):
                ok = True
                if f != C.GRUEN:
                    for j in range(1, min(P[f] + 1, i + 1)):
                        if seq[i - j] == f:
                            ok = False
                            break
                if ok:
                    seq.append(f)
                    rec()
                    seq.pop()

        rec()
        if best[1] is not None:
            out[L] = (best[0], best[1])
    return out


def dp_single(g, years):
    """Exakte DP für ein Beet: maximaler Gesamtertrag über `years` Jahre (erstes Jahr ohne Vorfrucht-Wirkung, Anbaupause hart)."""
    M, BASE = g.M, g.BASE
    P = [int(x) + 1 for x in g.pauses]   # Mindestalter = Pause + 1
    start = (-1,) + tuple(P[f] for f in range(C.NF - 1))
    best = {start: 0.0}
    for _ in range(years):
        nxt = {}
        for s, v in best.items():
            for f in range(C.NF):
                if f != C.GRUEN and s[1 + f] < P[f]:
                    continue
                ns = (f,) + tuple(1 if gg == f else min(s[1 + gg] + 1, P[gg]) for gg in range(C.NF - 1))
                val = v + BASE[f] * (M[s[0], f] if s[0] >= 0 else 1.0)
                if ns not in nxt or val > nxt[ns]:
                    nxt[ns] = val
        best = nxt
    return max(best.values())
