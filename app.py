"""Fruchtfolge im Gemüsegarten: Reihenfolge, Beetzahl und die Gier - interaktive Fall-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Gier gegen feste Folgen gegen Optimum (gemischt-ganzzahliges Programm), Dauerzyklus eines Beetes nach Karp, vorgerechnetes Raster Beetzahl x Vorfrucht.
Erträge, Vorfrucht-Faktoren und Überangebot sind Annahmen; die Anbaupausen folgen einem Merkblatt (README, „Ehrliche Grenzen“).
Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import ffg_constants as C
import ffg_cycle as CY
import ffg_evaluation as EV
import ffg_grid as G
import ffg_hand as H
import ffg_model as MD
import ffg_opt as OPT
import ffg_strategies as ST
import ffg_texts as TX
import ffg_visualization as V
from ffg_layout import dunkles_design, kopf_css
from ffg_pdf_export import build_pdf
from ffg_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)

st.set_page_config(page_title="Fruchtfolge im Gemüsegarten – Sebastian Hanisch", layout="wide")

PAUSE_NAMES = {C.PAUSE_LOWER: "Merkblatt, unteres Ende", C.PAUSE_UPPER: "Merkblatt, oberes Ende"}


@st.cache_data(show_spinner="Gier und feste Folgen werden gerechnet ...")
def _simple(garden):
    greedy = ST.greedy(garden)
    usual = ST.usual_plan(garden)
    best, per = ST.best_fixed_over_lengths(garden)
    return greedy, usual, best, per


@st.cache_data(show_spinner="Das exakte Programm rechnet (bis zum Zeitlimit) ...")
def _optimum(garden):
    return OPT.solve(garden)


@st.cache_data(show_spinner="Die rollierende Strategie rechnet ...")
def _rolling(garden, horizon):
    return OPT.rolling(garden, horizon)


@st.cache_data(show_spinner=False)
def _cycle(garden):
    mu, cyc = CY.karp(garden)
    per = CY.best_cycles(garden, 7)
    return mu, cyc, per


@st.cache_data(show_spinner=False)
def _grid():
    return G.load()


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ffg_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🥕 Fruchtfolge im Gemüsegarten")
st.markdown(
    """
Welches Gemüse gehört wohin, wenn dieselbe Familie erst nach **Jahren Anbaupause** auf dasselbe Beet zurück darf und die **Vorfrucht** den Ertrag der nächsten Kultur verändert? Die Demo vergleicht **Gier** (Greedy-Heuristik: jedes Jahr das beste zulässige Gemüse), **feste Folgen** und das **Optimum** und fragt: Wie viel verliert die Gier, wie wichtig ist die **Reihenfolge**, und passt die **Beetzahl** zur Folgenlänge? Für ein einzelnes Beet rechnet sie außerdem den **Dauerzyklus** (Karp).

Erträge, Vorfrucht-Faktoren und Überangebot sind **Annahmen**, die Anbaupausen folgen einem Merkblatt (Modellrechnung, keine Anbauempfehlung). Direkt darunter erklärt der Expander **💬 In einfachen Worten** das Ganze ohne Formeln. Weiter unten: die **Kernfragen**, dann die Expander **🔧 Wie wir das erreichen – vollständiger Methodenvergleich**, **📐 Mathematische Formulierung** und **⚠️ Annahmen, Grenzen und bekannte Probleme**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/fruchtfolge-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein erfundener Gemüsegarten mit zwei bis sechs gleichen Beeten und sieben Möglichkeiten je Beet und Jahr: Kohl, Nachtschatten, Kürbis, Wurzelgemüse, Zwiebel, Hülsenfrucht oder Gründüngung. Dieselbe Familie darf erst nach einer **Anbaupause** auf dasselbe Beet zurück, die **Vorfrucht** verändert den Ertrag der nächsten Pflanze, und ein weiteres Beet mit derselben Familie im selben Jahr bringt weniger. Die Anwendung vergleicht die **Gier** (jedes Jahr das Beste), **feste Folgen**, eine **Planung auf wenige Jahre** und den **besten Plan**.

Gefragt wird, wie viel die Gier verliert, wie wichtig die Reihenfolge ist und ob die Länge der Folge zur Beetzahl passt. Alle Erträge und Vorfrucht-Wirkungen sind Annahmen; die Anbaupausen folgen einem Merkblatt.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/fruchtfolge-erklaert.html)
        """
    )
# erklaerseite:einfach:end
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Garten**")
    beds = st.slider("Beete", *bounds("beds_slider"), key="beds_slider", help="Wie viele gleiche Beete es gibt (die Demo bietet bis sechs an; bei acht Beeten erreicht das exakte Programm schon bei zwölf Jahren das Zeitlimit).")
    years = st.slider("Jahre", *bounds("years_slider"), key="years_slider", help="Planungshorizont in Jahren.")
    st.markdown("**Vorfrucht und Überangebot (Annahmen)**")
    strength = st.slider("Stärke der Vorfrucht-Wirkung", *bounds("strength_slider"), key="strength_slider", step=0.25,
                         help="0 = die Vorfrucht ändert den Ertrag nicht; 1 = Grundannahme; 2 = doppelt so stark.")
    sat = st.slider("Überangebot (Anteil des Basisertrags)", *bounds("sat_slider"), key="sat_slider", step=0.25,
                    help="Jedes weitere Beet derselben Familie im selben Jahr kostet diesen Anteil des Basisertrags (Haushalt braucht nicht vier Beete Tomaten).")
    st.markdown("**Anbaupausen**")
    pause_set = st.radio("Pausen der übrigen Familien", [C.PAUSE_LOWER, C.PAUSE_UPPER], key="pause_radio", format_func=PAUSE_NAMES.get,
                         help="Spannen des Merkblatts: unteres Ende Nachtschatten 4, Kürbis 4, Wurzelgemüse 4, Zwiebel 4, Hülsenfrucht 3; oberes Ende 4 / 5 / 5 / 4 / 4.")
    kohl = st.slider("Anbaupause Kohl (Jahre)", *bounds("kohl_slider"), key="kohl_slider", help="Merkblatt: 4 bis 5 Jahre; auf von Kohlhernie gefährdeten Flächen noch länger.")
    st.markdown("**Rollierende Strategie**")
    horizon = st.slider("Planungshorizont (Jahre)", *bounds("horizon_slider"), key="horizon_slider",
                        help="Wie viele Jahre die rollierende Strategie (Rolling Horizon) vorausplant, bevor sie das erste Jahr festschreibt.")

sync_query_params({
    "beds_slider": int(beds), "years_slider": int(years), "strength_slider": float(strength), "sat_slider": float(sat),
    "pause_radio": int(pause_set), "kohl_slider": int(kohl), "horizon_slider": int(horizon),
})

garden = MD.garden_from_settings(beds, years, strength, sat, pause_set, kohl)
greedy_plan, usual_plan, best_fixed, per_len = _simple(garden)
opt_plan, opt_info = _optimum(garden)
roll_plan = _rolling(garden, int(horizon))
opt_value = MD.plan_value(opt_plan, garden) if opt_plan is not None else None

rows = [{"name": "Gier", "plan": greedy_plan}]
if usual_plan is not None:
    rows.append({"name": "Gängige Fünfjahresfolge", "plan": usual_plan})
if best_fixed is not None:
    rows.append({"name": f"Beste feste Folge (Länge {best_fixed[2]})", "plan": ST.fixed_plan(garden, best_fixed[1])})
rows.append({"name": f"Rollierend (Horizont {int(horizon)})", "plan": roll_plan})
if opt_plan is not None:
    rows.append({"name": "Optimum" if opt_info["status"] == 0 else "Beste gefundene Lösung (Zeitlimit)", "plan": opt_plan})
for r in rows:
    r["value"] = MD.plan_value(r["plan"], garden)
    r["pct"] = EV.pct_vs(r["value"], opt_value) if opt_value else None
    r["problems"] = MD.check_plan(r["plan"], garden)

tab_hand, tab1, tab2, tab3, tab_limits = st.tabs(["✋ Von Hand", "🥕 Garten planen", "🔁 Dauerzyklus", "🗺️ Beetzahl und Vorfrucht", "⚠️ Grenzen"])

# --- Von Hand ------------------------------------------------------------------------------------------------------------------------------
with tab_hand:
    st.markdown(
        "Drei Familien in **exakten Brüchen**: Nachtschatten N (Basis 12), Wurzelgemüse W (7), Hülsenfrucht H (5), Anbaupause 2 (zwei Jahre ohne dieselbe Familie, bei drei Jahren Planung also jede Familie höchstens einmal). "
        "Vorfrucht: N nach H ×6/5, N nach W ×19/20, W nach N ×19/20, W nach H ×11/10, sonst ×1. Überangebot: ein weiteres Beet derselben Familie im selben Jahr kostet die Hälfte des Basisertrags."
    )
    seqs = H.all_sequences()
    st.markdown("**Ein Beet, drei Jahre: alle sechs Folgen**")
    st.dataframe(
        [{"Folge": "".join(s), "Ertrag (Bruch)": str(H.bed_value(s)), "Ertrag": round(float(H.bed_value(s)), 2)} for s in seqs],
        hide_index=True, width="stretch",
    )
    bs = H.best_single()
    st.markdown(f"Beste Folge: **{''.join(bs)}** mit **{H.bed_value(bs)}** = {float(H.bed_value(bs)):.1f}.")
    st.markdown("**Zwei Beete, drei Jahre: Überangebot**")
    hc1, hc2 = st.columns(2)
    labels = ["".join(s) for s in seqs]
    a_lab = hc1.selectbox("Beet 1", labels, index=labels.index("WHN"), key="hand_bed1")
    b_lab = hc2.selectbox("Beet 2", labels, index=labels.index("WHN"), key="hand_bed2")
    tot = H.total_value((tuple(a_lab), tuple(b_lab)))
    st.metric("Gesamtertrag beider Beete", f"{float(tot):.2f}", delta=f"= {tot}", delta_color="off")
    bp = H.best_pair()
    st.markdown(
        f"Das Optimum über alle 36 Paare ist **{''.join(bp[1])}** und **{''.join(bp[2])}** (um ein Jahr verschoben) mit **{bp[0]}** = {float(bp[0]):.2f}. "
        f"Beide Beete mit derselben besten Folge bringen nur {H.total_value((bs, bs))} = {float(H.total_value((bs, bs))):.1f}, weil jedes Jahr dieselbe Familie doppelt steht."
    )

# --- Garten planen -------------------------------------------------------------------------------------------------------------------------
with tab1:
    st.markdown("## 📊 Ergebnis: Gesamtertrag über alle Beete und Jahre")
    greedy_row = rows[0]
    m1, m2, m3 = st.columns(3)
    m1.metric("Optimum" if opt_info["status"] == 0 else "Beste gefundene Lösung", f"{opt_value:.1f}" if opt_value is not None else "–", delta="Referenz", delta_color="off")
    m2.metric("Gier", f"{greedy_row['value']:.1f}", delta=f"{greedy_row['pct']:+.1f} % zum Optimum" if greedy_row["pct"] is not None else None, delta_color="inverse")
    fixed_rows = [r for r in rows if r["name"].startswith("Beste feste")]
    if fixed_rows:
        m3.metric(fixed_rows[0]["name"], f"{fixed_rows[0]['value']:.1f}", delta=f"{fixed_rows[0]['pct']:+.1f} % zum Optimum" if fixed_rows[0]["pct"] is not None else None, delta_color="inverse")
    st.caption(
        "Delta: mein Wert minus Referenz in Prozent des Optimums, negativ ist schlechter. " + EV.lueckentext(opt_info)
    )
    st.dataframe(
        [{"Strategie": r["name"], "Gesamtertrag": round(r["value"], 2), "zum Optimum (%)": None if r["pct"] is None else round(r["pct"], 2),
          "Anbaupause eingehalten": "ja" if not r["problems"] else "NEIN"} for r in rows],
        hide_index=True, width="stretch",
        column_config={"zum Optimum (%)": st.column_config.NumberColumn(format="%.2f %%")},
    )
    st.plotly_chart(V.fig_strategies(rows, opt_value), width="stretch", key="strat_chart")

    st.markdown("### Plan als Beet-Raster")
    st.markdown(V.legend_markdown(), unsafe_allow_html=True)
    pick = st.selectbox("Strategie", [r["name"] for r in rows], index=len(rows) - 1, key="plan_select")
    sel = next(r for r in rows if r["name"] == pick)
    st.plotly_chart(V.fig_plan(sel["plan"], pick), width="stretch", key="plan_chart")
    series = {r["name"]: MD.yearly_value(r["plan"], garden) for r in rows}
    st.plotly_chart(V.fig_years(series), width="stretch", key="years_chart")
    st.caption("Ertrag je Jahr nach Abzug des Überangebots. Bei festen Folgen sind die Beete um je ein Jahr gegeneinander verschoben.")

# --- Dauerzyklus ---------------------------------------------------------------------------------------------------------------------------
mu, cyc, per_cycles = _cycle(garden)
with tab2:
    st.markdown("## 🔁 Dauerzyklus eines einzelnen Beetes")
    c1, c2 = st.columns(2)
    c1.metric("Bester Dauerertrag je Jahr (Karp)", f"{mu:.3f}")
    c2.metric("Länge des besten Zyklus", f"{len(cyc)} Jahre")
    st.markdown("Zyklus: **" + " → ".join(C.FAM[f] for f in cyc) + "**")
    st.plotly_chart(V.fig_cycles(per_cycles, mu), width="stretch", key="cycle_chart")
    long_dp = CY.dp_single(garden, 96) / 96
    st.caption(
        f"Die Säulen zeigen die beste zyklische Folge je Länge (Aufzählung bis Länge 7, Wiederholungen erlaubt); die Linie ist der Dauerertrag nach Karp (größter mittlerer Ertrag "
        f"aller Zyklen, auch längerer). Gegenprobe: die exakte Rückwärtsrechnung über 96 Jahre ergibt {long_dp:.3f} je Jahr (nähert sich von oben dem Dauerertrag, "
        "weil die Rechnung ohne Vorfrucht und ohne Pausen aus früheren Jahren beginnt und am Ende nicht nach der Zukunft fragt; beides hebt den Wert, der Abstand schrumpft mit der Länge)."
    )
    usual_mean = CY.cycle_mean(list(C.USUAL_ORDER), garden) if ST.sequence_allowed(C.USUAL_ORDER, garden.pauses) else None
    if usual_mean is not None:
        st.markdown(f"Die gängige Fünfjahresfolge (Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht) erreicht {usual_mean:.3f} je Jahr, das sind {-EV.pct_vs(usual_mean, mu):.1f} % weniger.")

# --- Beetzahl und Vorfrucht ----------------------------------------------------------------------------------------------------------------
with tab3:
    st.markdown("## 🗺️ Beetzahl und Vorfrucht (vorgerechnetes Raster)")
    grid = _grid()
    if not grid:
        st.info("Das Referenzraster fehlt (data/raster.csv).")
    else:
        metrics = {"Gier": "gier", "Gängige Fünfjahresfolge": "usual", "Beste feste Folge": "best_fixed", "Feste Fünfjahresfolge": "fixed5",
                   "Feste Sechsjahresfolge": "fixed6", "Feste Siebenjahresfolge": "fixed7"}
        metric_name = st.selectbox("Kennzahl (Abstand zum Optimum)", list(metrics), key="raster_metric")
        near_s = min(C.GRID_STRENGTH, key=lambda x: abs(x - float(strength)))
        cur_beds = min(max(int(beds), min(C.GRID_BEDS)), max(C.GRID_BEDS))
        st.plotly_chart(V.fig_raster(grid, metrics[metric_name], C.DEFAULT_SAT, current=(cur_beds, near_s), title=metric_name), width="stretch", key="raster_chart")
        best_len = {b: next(r["best_len"] for r in grid if r["beds"] == b and abs(r["strength"] - 1.0) < 1e-9 and abs(r["sat"] - C.DEFAULT_SAT) < 1e-9) for b in C.GRID_BEDS}
        st.caption(
            "Prozent des Optimums, negativ ist schlechter; gerechnet für zwölf Jahre, Anbaupausen am unteren Ende des Merkblatts (Kohl 4), Überangebot 0,5. "
            f"◎ markiert die nächstliegende Zelle zu Ihren Reglern. Länge der besten festen Folge bei Stärke 1 je Beetzahl: "
            + ", ".join(f"{b} Beete: {best_len[b]} Jahre" for b in C.GRID_BEDS) + "."
        )
        if abs(float(sat) - C.DEFAULT_SAT) > 1e-9 or int(years) != C.GRID_YEARS or int(pause_set) != C.PAUSE_LOWER or int(kohl) != C.DEFAULT_KOHL:
            st.warning("Ihre Regler weichen von den Annahmen des Rasters ab (Überangebot 0,5, zwölf Jahre, Pausen unteres Ende, Kohl 4): die Tabelle in „Garten planen“ rechnet Ihre Einstellung live.")
        slices = [r for r in grid if abs(r["sat"] - C.DEFAULT_SAT) > 1e-9]
        if slices:
            st.markdown("**Überangebot 0 und 1,0 (Stärke 1)**")
            st.dataframe(
                [{"Beete": r["beds"], "Überangebot": r["sat"], "Gier (%)": r["gier"], "gängige Folge (%)": r["usual"], "feste 5er (%)": r["fixed5"],
                  "feste 6er (%)": r["fixed6"], "feste 7er (%)": r["fixed7"]} for r in slices],
                hide_index=True, width="stretch",
            )

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------
with tab_limits:
    st.markdown(TX.ASSUMPTIONS_MARKDOWN)

# --- Kernfragen ----------------------------------------------------------------------------------------------------------------------------
st.markdown("## ❓ Kernfragen")
st.markdown("**Wie viel verliert die Gier?**")
kind, text = EV.gier_verdikt(greedy_row["pct"], float(strength))
getattr(st, kind)(text)
st.markdown("**Passen Beetzahl und Folgenlänge?**")
if best_fixed is not None:
    best_pct = EV.pct_vs(best_fixed[0], opt_value) if opt_value else None
    short_len = min(per_len)
    short_pct = EV.pct_vs(per_len[short_len][0], opt_value) if opt_value else None
    kind2, text2 = EV.passung_verdikt(int(beds), best_fixed[2], best_pct, short_len, short_pct)
else:
    kind2, text2 = EV.passung_verdikt(int(beds), 0, None)
getattr(st, kind2)(text2)
kind3, text3 = EV.usual_verdikt(next((r["pct"] for r in rows if r["name"] == "Gängige Fünfjahresfolge"), None))
getattr(st, kind3)(text3)

pdf_bytes = build_pdf(
    {"Beete": beds, "Jahre": years, "Stärke": strength, "Überangebot": sat, "Pausen": PAUSE_NAMES[int(pause_set)], "Kohl-Pause": kohl, "Horizont": horizon},
    [{"name": r["name"], "value": r["value"], "pct": r["pct"]} for r in rows], EV.lueckentext(opt_info), (mu, cyc),
)
st.download_button("📄 Ergebnis als PDF", data=pdf_bytes, file_name="fruchtfolge-garten.pdf", mime="application/pdf", key="pdf_download")

st.markdown("---")

# --- Expander ------------------------------------------------------------------------------------------------------------------------------
with st.expander("🔧 Wie wir das erreichen – vollständiger Methodenvergleich"):
    st.markdown(TX.METHODS_MARKDOWN)

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/fruchtfolge-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind Beete, Jahre und sieben Optionen je Beet und Jahr (sechs Gemüsefamilien und Gründüngung) mit Basisertrag, Anbaupause und Vorfrucht-Faktoren. Gesucht ist ein Plan, der den Gesamtertrag so groß wie möglich macht, ohne dass eine Familie vor Ablauf ihrer Anbaupause auf demselben Beet wiederkehrt.

| Symbol | Bedeutung |
|---|---|
| $y_{b,t,f}$ | 1, wenn auf Beet $b$ im Jahr $t$ die Familie $f$ steht |
| $z_{b,t,q,f}$ | Übergang von Familie $q$ im Vorjahr zu $f$ (Fluss zwischen aufeinanderfolgenden Jahren) |
| $r_f$, $p_f$ | Basisertrag und Anbaupause (Jahre ohne die Familie) der Familie $f$ |
| $m_{q,f}$ | Vorfrucht-Faktor: Ertragsfaktor für $f$ nach $q$ |
| $c_f$ | Abzug für ein weiteres Beet derselben Familie im selben Jahr, $c_f=\sigma r_f$ |
| $e_{t,f}$ | Überangebot: Zahl der Beete mit $f$ im Jahr $t$ minus 1 (nicht negativ) |
| $D_k(v)$, $n$ | größtes Gewicht eines Weges mit $k$ Kanten, der in Zustand $v$ endet; Zahl der Zustände |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/fruchtfolge-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(r"""$$
\max\ \sum_{b}\sum_{f} r_f\,y_{b,1,f}+\sum_{b}\sum_{t\ge 2}\sum_{q,f} r_f\,m_{q,f}\,z_{b,t,q,f}-\sum_{t}\sum_{f} c_f\,e_{t,f}
$$""")
    st.markdown(r"""$$
\sum_{f} y_{b,t,f}=1,\qquad \sum_{q} z_{b,t,q,f}=y_{b,t,f},\qquad \sum_{f} z_{b,t,q,f}=y_{b,t-1,q}
$$""")
    st.markdown(r"""$$
\sum_{s=t}^{t+p_f} y_{b,s,f}\le 1\quad\text{für alle } b,\,f\ne\text{Gründüngung},\,t
$$""")
    st.markdown(r"""$$
e_{t,f}\ge \sum_{b} y_{b,t,f}-1,\qquad y_{b,t,f}\in\{0,1\},\quad z,e\ge 0
$$""")
    st.markdown(r"""$$
\mu^*=\max_{v}\ \min_{0\le k<n}\ \frac{D_n(v)-D_k(v)}{n-k},\qquad D_k(v)=\text{größtes Gewicht eines Weges mit }k\text{ Kanten, der in }v\text{ endet}
$$""")
    st.markdown(TX.MATH_NOTE)

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(TX.ASSUMPTIONS_MARKDOWN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
