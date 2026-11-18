"""Modell: Garten mit Beeten, Jahren, Familien; Ertrag eines Plans; unabhängiger Prüfer der Anbaupause.

Ein Plan ist ein Array (Beete, Jahre) von Familienindizes. Ertrag = Summe über Beete und Jahre von Basis(f) * Vorfrucht(vorher, f)
(im ersten Jahr ohne Vorfrucht-Wirkung) minus Überangebot: jedes weitere Beet derselben Familie im selben Jahr kostet sat * Basis(f).
Anbaupause k (Merkblatt): mindestens k Jahre ohne dieselbe Familie auf demselben Beet, die Rückkehr ist frühestens im Jahr k + 1 danach möglich
(hart; Gründüngung ausgenommen). Gleichwertig: höchstens ein Stand in k + 1 aufeinanderfolgenden Jahren."""

from dataclasses import dataclass, field

import numpy as np

import ffg_constants as C


def vorfrucht_matrix(strength, zehrer=C.ZEHRER):
    """m[vorher, nachher]: Faktor auf den Ertrag. Grundannahmen (Stärke 1): Starkzehrer nach Starkzehrer 0,8, nach Mittelzehrer 0,95,
    nach Hülsenfrucht 1,2, nach Gründüngung 1,3; Mittelzehrer nach Starkzehrer 0,95, nach Mittelzehrer 1,0, nach Hülsenfrucht 1,1, nach Gründüngung 1,15;
    Hülsenfrucht und Gründüngung unabhängig von der Vorfrucht. Stärke s: Faktor = 1 + s * (Grundfaktor - 1)."""
    n = len(zehrer)
    m0 = np.ones((n, n))
    for p in range(n):
        for q in range(n):
            if zehrer[q] == "stark":
                m0[p, q] = {"stark": 0.8, "mittel": 0.95, "schwach": 1.0, "sammler": 1.2}[zehrer[p]]
                if p == C.GRUEN:
                    m0[p, q] = 1.3
            elif zehrer[q] == "mittel":
                m0[p, q] = {"stark": 0.95, "mittel": 1.0, "schwach": 1.0, "sammler": 1.1}[zehrer[p]]
                if p == C.GRUEN:
                    m0[p, q] = 1.15
    return 1 + strength * (m0 - 1)


@dataclass(frozen=True)
class Garden:
    beds: int = C.DEFAULT_BEDS
    years: int = C.DEFAULT_YEARS
    strength: float = C.DEFAULT_STRENGTH
    sat: float = C.DEFAULT_SAT
    pauses: tuple = C.PAUSE_LOW
    base: tuple = C.BASE
    zehrer: tuple = C.ZEHRER

    @property
    def M(self):
        return vorfrucht_matrix(self.strength, self.zehrer)

    @property
    def SAT(self):
        return self.sat * np.array(self.base)

    @property
    def BASE(self):
        return np.array(self.base)


def garden_from_settings(beds, years, strength, sat, pause_set, kohl):
    """Garten aus den Reglerwerten: Pausen der übrigen Familien nach dem Merkblatt (unteres oder oberes Ende), Kohl-Pause aus dem Regler."""
    pauses = list(C.PAUSE_LOW if pause_set == C.PAUSE_LOWER else C.PAUSE_HIGH)
    pauses[0] = int(kohl)
    return Garden(beds=int(beds), years=int(years), strength=float(strength), sat=float(sat), pauses=tuple(pauses))


def check_plan(plan, g):
    """Unabhängiger Prüfer: Liste der Verstöße gegen Einfachwahl und Anbaupause (leer = zulässig)."""
    plan = np.asarray(plan)
    problems = []
    B, T = plan.shape
    if B != g.beds or T != g.years:
        problems.append(f"Form {plan.shape} statt ({g.beds}, {g.years})")
    if plan.min() < 0 or plan.max() >= C.NF:
        problems.append("Familienindex außerhalb des Bereichs")
        return problems
    for b in range(B):
        for t in range(T):
            f = int(plan[b, t])
            if f == C.GRUEN:
                continue
            k = g.pauses[f]
            window = plan[b, max(0, t - k):t]
            if f in window:
                problems.append(f"Beet {b + 1}, Jahr {t + 1}: {C.FAM[f]} stand in den {k} Jahren davor (Anbaupause {k} Jahre)")
    return problems


def plan_value(plan, g, parts=False):
    """Ertrag des Plans. parts=True: (Gesamt, Roherträge, Überangebot-Abzug)."""
    plan = np.asarray(plan)
    M, BASE, SAT = g.M, g.BASE, g.SAT
    B, T = plan.shape
    gross = BASE[plan].sum()
    if T > 1:
        gross -= (BASE[plan[:, 1:]] * (1 - M[plan[:, :-1], plan[:, 1:]])).sum()
    over = 0.0
    for t in range(T):
        counts = np.bincount(plan[:, t], minlength=C.NF)
        over += float((SAT * np.maximum(counts - 1, 0)).sum())
    return (gross - over, gross, over) if parts else gross - over


def yearly_value(plan, g):
    """Ertrag je Jahr (nach Abzug des Überangebots), Array der Länge Jahre."""
    plan = np.asarray(plan)
    M, BASE, SAT = g.M, g.BASE, g.SAT
    B, T = plan.shape
    out = np.zeros(T)
    for t in range(T):
        v = BASE[plan[:, t]].sum()
        if t > 0:
            v -= (BASE[plan[:, t]] * (1 - M[plan[:, t - 1], plan[:, t]])).sum()
        counts = np.bincount(plan[:, t], minlength=C.NF)
        out[t] = v - float((SAT * np.maximum(counts - 1, 0)).sum())
    return out
