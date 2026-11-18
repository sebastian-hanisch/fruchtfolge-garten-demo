"""Handbeispiel in exakten Brüchen: drei Familien N (Nachtschatten, Basis 12), W (Wurzelgemüse, 7), H (Hülsenfrucht, 5), Anbaupause 2 für alle (zwei Jahre ohne dieselbe Familie, bei drei Jahren Planung also jede Familie höchstens einmal),
Überangebot 1/2 des Basisertrags. Vorfrucht-Faktoren: N nach H 6/5, N nach W 19/20, W nach N 19/20, W nach H 11/10, sonst 1.
Dieselben Regeln wie ffg_model, aber mit `fractions.Fraction`: jede Zahl lässt sich von Hand nachrechnen (tests/)."""

import itertools
from fractions import Fraction as Fr

HAND_BASE = {"N": Fr(12), "W": Fr(7), "H": Fr(5)}
HAND_M = {("H", "N"): Fr(6, 5), ("W", "N"): Fr(19, 20), ("N", "W"): Fr(19, 20), ("H", "W"): Fr(11, 10)}
HAND_SAT = Fr(1, 2)
HAND_NAMES = {"N": "Nachtschatten", "W": "Wurzelgemüse", "H": "Hülsenfrucht"}


def factor(prev, f):
    return HAND_M.get((prev, f), Fr(1))


def bed_value(seq):
    """Ertrag eines Beetes über die Jahre der Folge (erstes Jahr ohne Vorfrucht-Wirkung)."""
    return sum(HAND_BASE[f] * (factor(seq[i - 1], f) if i else 1) for i, f in enumerate(seq))


def all_sequences():
    """Alle sechs Folgen über drei Jahre (Anbaupause 3: jede Familie genau einmal)."""
    return list(itertools.permutations("NWH"))


def total_value(plan):
    """Ertrag mehrerer Beete (Tupel von Folgen) mit Überangebot: jedes weitere Beet derselben Familie im selben Jahr kostet HAND_SAT * Basis."""
    v = sum(bed_value(s) for s in plan)
    for t in range(len(plan[0])):
        col = [s[t] for s in plan]
        for f in HAND_BASE:
            v -= HAND_BASE[f] * HAND_SAT * max(col.count(f) - 1, 0)
    return v


def best_single():
    return max(all_sequences(), key=bed_value)


def best_pair():
    """Beste Zuordnung zweier Beete über drei Jahre (alle 36 Paare). Rückgabe (Wert, Folge Beet 1, Folge Beet 2)."""
    seqs = all_sequences()
    return max(((total_value((a, b)), a, b) for a in seqs for b in seqs), key=lambda x: x[0])
