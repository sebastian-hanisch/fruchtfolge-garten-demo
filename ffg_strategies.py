"""Strategien ohne Programm: Gier, feste Folgen (gängige Vierfelder-Folge, beste feste Folge je Länge)."""

import itertools

import numpy as np

import ffg_constants as C
import ffg_model as MD


def feasible_family(history, f, pauses):
    """f darf auf einem Beet stehen, wenn es in den letzten pause(f) Jahren nicht stand (Gründüngung immer)."""
    if f == C.GRUEN:
        return True
    k = pauses[f]
    return k <= 0 or f not in history[-k:]


def greedy(g):
    """Gier: Jahr für Jahr, Beet für Beet die Familie mit dem größten Zugewinn (Ertrag mit Vorfrucht minus Überangebot), die die Anbaupause einhält."""
    B, T = g.beds, g.years
    M, BASE, SAT = g.M, g.BASE, g.SAT
    plan = np.zeros((B, T), dtype=int)
    for t in range(T):
        counts = np.zeros(C.NF, int)
        for b in range(B):
            best, bf = -1e18, None
            hist = list(plan[b, :t])
            for f in range(C.NF):
                if not feasible_family(hist, f, g.pauses):
                    continue
                gain = BASE[f] * (M[plan[b, t - 1], f] if t > 0 else 1.0) - (SAT[f] if counts[f] >= 1 else 0.0)
                if gain > best + 1e-12:
                    best, bf = gain, f
            plan[b, t] = bf
            counts[bf] += 1
    return plan


def fixed_plan(g, seq):
    """Feste Folge: Beet b startet an Position b (mod Länge) der Folge."""
    L = len(seq)
    seq = np.asarray(seq)
    idx = (np.arange(g.years)[None, :] + np.arange(g.beds)[:, None]) % L
    return seq[idx]


def sequence_allowed(seq, pauses):
    """Eine Folge ohne Wiederholung (zyklisch, Länge L) darf nur Familien enthalten, deren Pause kürzer ist als die Folge:
    zwischen zwei Ständen liegen L - 1 freie Jahre, gefordert sind pause."""
    L = len(seq)
    return all(f == C.GRUEN or pauses[f] <= L - 1 for f in seq)


def usual_plan(g):
    """Gängige Folge (Annahme): die Vierfelder-Gartenregel (zwei Starkzehrer, Mittelzehrer, Hülsenfrucht) um ein Feld verlängert: Nachtschatten, Kohl,
    Wurzelgemüse, Zwiebel, Hülsenfrucht; None, wenn eine Pause länger als vier Jahre ist (die Folge hat fünf Jahre)."""
    if not sequence_allowed(C.USUAL_ORDER, g.pauses):
        return None
    return fixed_plan(g, C.USUAL_ORDER)


def best_fixed(g, L):
    """Beste feste Folge der Länge L (alle Folgen ohne Wiederholung aus den sieben Optionen, Anbaupause eingehalten), bewertet über alle Beete und Jahre.
    Rückgabe (Ertrag, Folge) oder (None, None), wenn keine Folge zulässig ist."""
    M, BASE, SAT = g.M, g.BASE, g.SAT
    B, T = g.beds, g.years
    idx = (np.arange(T)[None, :] + np.arange(B)[:, None]) % L
    best, best_seq = -1e18, None
    for seq in itertools.permutations(range(C.NF), L):
        if not sequence_allowed(seq, g.pauses):
            continue
        s = np.asarray(seq)
        plan = s[idx]
        v = MD.plan_value(plan, g)
        if v > best + 1e-9:
            best, best_seq = v, seq
    if best_seq is None:
        return None, None
    return best, best_seq


def best_fixed_over_lengths(g, lengths=(3, 4, 5, 6, 7)):
    """Beste feste Folge über die Längen; Rückgabe (Ertrag, Folge, Länge) und das Ergebnis je Länge."""
    per = {}
    for L in lengths:
        v, s = best_fixed(g, L)
        if s is not None:
            per[L] = (v, s)
    if not per:
        return None, per
    L = max(per, key=lambda k: per[k][0])
    return (per[L][0], per[L][1], L), per
