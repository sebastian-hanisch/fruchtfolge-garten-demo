"""Plotly-Figuren (alle Achsen fest, kein Zoomen: Touch-Scrollen bleibt nicht am Diagramm hängen)."""

import numpy as np
import plotly.graph_objects as go

import ffg_constants as C

ABBR = ("Koh", "Nac", "Küb", "Wur", "Zwi", "Hül", "Grü")


def _fixed(fig, height=340):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation="h", y=-0.2))
    return fig


def _colorscale():
    n = C.NF
    scale = []
    for i, col in enumerate(C.FAM_COLORS):
        scale.append([i / n, col])
        scale.append([(i + 1) / n, col])
    return scale


def fig_plan(plan, title):
    """Plan als Raster Beet x Jahr, Farbe und Kürzel je Familie."""
    plan = np.asarray(plan)
    B, T = plan.shape
    text = [[ABBR[int(f)] for f in row] for row in plan]
    fig = go.Figure(go.Heatmap(
        z=plan, x=list(range(1, T + 1)), y=[f"Beet {b + 1}" for b in range(B)], text=text, texttemplate="%{text}",
        colorscale=_colorscale(), zmin=-0.5, zmax=C.NF - 0.5, showscale=False, xgap=2, ygap=2,
        hovertemplate="%{y}, Jahr %{x}<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Jahr", dtick=1)
    fig.update_layout(title=title)
    return _fixed(fig, 120 + 46 * B)


def legend_markdown():
    """Farblegende der Familien als Markdown-Zeile."""
    parts = [f"<span style='background:{col};padding:2px 8px;border-radius:4px;color:#222'>{ABBR[i]} = {C.FAM[i]}</span>" for i, col in enumerate(C.FAM_COLORS)]
    return " ".join(parts)


def fig_years(series):
    """Ertrag je Jahr für mehrere Pläne. series: {Name: Array}."""
    fig = go.Figure()
    for name, vals in series.items():
        fig.add_trace(go.Scatter(x=list(range(1, len(vals) + 1)), y=list(vals), mode="lines+markers", name=name))
    fig.update_xaxes(title="Jahr", dtick=1)
    fig.update_yaxes(title="Ertrag im Jahr (alle Beete)")
    return _fixed(fig, 330)


def fig_strategies(rows, opt_value):
    """Gesamtertrag je Strategie (Balken) mit Abstand zum Optimum im Text."""
    names = [r["name"] for r in rows]
    vals = [r["value"] for r in rows]
    text = [f"{v:.1f}" + ("" if opt_value in (None, 0) else f" ({100 * (v / opt_value - 1):+.1f} %)") for v in vals]
    fig = go.Figure(go.Bar(y=names, x=vals, orientation="h", text=text, textposition="auto", marker_color=C.FAM_COLORS[0]))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Gesamtertrag")
    return _fixed(fig, 120 + 44 * len(rows))


def fig_cycles(per_len, mu, years_hint=None):
    """Mittlerer Ertrag je Jahr der besten zyklischen Folge je Länge, dazu der Dauerertrag nach Karp als Linie."""
    lens = sorted(per_len)
    fig = go.Figure(go.Bar(x=[str(L) for L in lens], y=[per_len[L][0] for L in lens], marker_color=C.FAM_COLORS[5], name="beste Folge dieser Länge"))
    fig.add_hline(y=mu, line_dash="dash", line_color=C.FAM_COLORS[1], annotation_text=f"Dauerertrag nach Karp {mu:.3f}", annotation_position="top left")
    lo = min(per_len[L][0] for L in lens)
    fig.update_yaxes(title="mittlerer Ertrag je Jahr", range=[max(0.0, min(lo, mu) * 0.9), mu * 1.04])
    fig.update_xaxes(title="Länge der Folge (Jahre)", type="category")
    return _fixed(fig, 320)


def fig_raster(grid, metric, sat, current=None, title=""):
    """Heatmap Beetzahl x Vorfrucht-Stärke für eine Kennzahl (Abstand zum Optimum in %), nur Zeilen mit dem gegebenen Überangebot."""
    rows = [r for r in grid if abs(r["sat"] - sat) < 1e-9 and r.get(metric) is not None]
    beds = sorted({r["beds"] for r in rows})
    strengths = sorted({r["strength"] for r in rows})
    z = [[next((r[metric] for r in rows if r["beds"] == b and abs(r["strength"] - s) < 1e-9), None) for s in strengths] for b in beds]
    text = [["" if v is None else f"{v:.1f}" for v in row] for row in z]
    fig = go.Figure(go.Heatmap(
        z=z, x=[f"{s:g}" for s in strengths], y=[str(b) for b in beds], text=text, texttemplate="%{text}", colorscale="RdYlGn", zmin=-20, zmax=0,
        colorbar=dict(title="% zum<br>Optimum"), hovertemplate="Beete %{y}, Stärke %{x}: %{text} %<extra></extra>",
    ))
    if current and current[0] in beds and any(abs(current[1] - s) < 1e-9 for s in strengths):
        # auf Kategorieachsen zählen Positionen (0, 1, ...), nicht die Beschriftungen: Text wie "4" würde als Zahl 4 gelesen und die Marke verrutschen
        xi = next(i for i, s in enumerate(strengths) if abs(current[1] - s) < 1e-9)
        fig.add_annotation(x=xi, y=beds.index(current[0]), text="◎", showarrow=False, font=dict(size=24, color="black"))
    fig.update_xaxes(title="Stärke der Vorfrucht-Wirkung", type="category")
    fig.update_yaxes(title="Beete", type="category")
    fig.update_layout(title=title)
    return _fixed(fig, 330)
