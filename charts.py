import numpy as np, plotly.graph_objects as go
from models import sensitivity
from i18n import T

NAVY, GREEN, LGREEN, RED, GREY, GRID = "#0d1b2a", "#1a6b5a", "#a7c4b9", "#dc2626", "#8a94a6", "#e7e9ec"
BASE = dict(template="plotly_white", font=dict(family="Inter, Arial, sans-serif", size=13, color=NAVY),
            margin=dict(l=50, r=20, t=55, b=45), height=380, title_font=dict(size=15))

def fnum(v, d=2, lang="it"):
    s = f"{v:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") if lang == "it" else s
def fpct(v, d=1, lang="it", sign=False):
    s = f"{v*100:{'+' if sign else ''}.{d}f}%"
    return s.replace(".", ",") if lang == "it" else s

def chart_value(price, poster, yours, lang):
    t = T[lang]; col = GREEN if yours > price else RED
    names = [t["market"], t["poster"], t["yours"]]; vals = [price, poster, yours]
    fig = go.Figure(go.Bar(x=names, y=vals, marker_color=[GREY, LGREEN, col], width=.55,
                           text=[fnum(v, 3 if (i == 0 and v < 20) else 2, lang) for i, v in enumerate(vals)], textposition="outside", cliponaxis=False,
                           hovertemplate="%{x}: € %{y:.2f}<extra></extra>"))
    fig.update_layout(title=t["c_value"], yaxis_title="€", showlegend=False, **{**BASE, "height": 340})
    fig.update_yaxes(range=[0, max(vals) * 1.22], gridcolor=GRID)
    return fig

def chart_fcf(res, lang):
    t = T[lang]; yrs = [str(y) for y in res["years"]]
    fig = go.Figure()
    fig.add_bar(x=yrs, y=res["fcf"] / 1000, name=t["fcf_nom"], marker_color=GREEN, hovertemplate="%{x}: € %{y:.3f} bn<extra></extra>")
    fig.add_bar(x=yrs, y=res["pv"] / 1000, name=t["fcf_pv"], marker_color=LGREEN, hovertemplate="%{x}: € %{y:.3f} bn<extra></extra>")
    fig.update_layout(title=t["c_fcf"], barmode="group", legend=dict(orientation="h", y=-0.15), yaxis_title="€ bn", **BASE)
    fig.update_yaxes(gridcolor=GRID)
    return fig

def chart_bridge(res, lang):
    t = T[lang]; items = res["bridge"]
    x = [t["bridge"][k] for k, _ in items]; y = [v / 1000 for _, v in items]
    meas = ["total" if k in ("ev", "equity") else "relative" for k, _ in items]
    # EV e Equity sono totali: l'asse parte da zero, i componenti prima di EV sono relativi dentro la stessa cascata
    fig = go.Figure(go.Waterfall(x=x, y=y, measure=meas, text=[f"{v:+.1f}" if m == "relative" else f"{v:.1f}" for v, m in zip(y, meas)],
        textposition="outside", connector=dict(line=dict(color=GREY, width=1)),
        increasing=dict(marker=dict(color=GREEN)), decreasing=dict(marker=dict(color=RED)), totals=dict(marker=dict(color=NAVY)),
        hovertemplate="%{x}: € %{y:.2f} bn<extra></extra>"))
    fig.update_layout(title=t["c_bridge"], showlegend=False, yaxis_title="€ bn", **{**BASE, "height": 420})
    fig.update_yaxes(gridcolor=GRID); fig.update_xaxes(tickangle=-30)
    return fig

def chart_heat(model, lang):
    t = T[lang]
    ws, gs, grid = sensitivity(model)
    zmin, zmax = float(np.nanmin(grid)), float(np.nanmax(grid))
    zmin, zmax = min(zmin, model.price - 0.01), max(zmax, model.price + 0.01)     # il prezzo cade sempre nella scala
    pivot = (model.price - zmin) / (zmax - zmin)                                   # giallo = valore uguale al prezzo
    fig = go.Figure(go.Heatmap(z=grid, x=[fpct(w, 2, lang) for w in ws], y=[fpct(g, 1, lang) for g in gs],
        zmin=zmin, zmax=zmax, colorscale=[[0, "#fca5a5"], [pivot, "#fef9c3"], [1, "#15803d"]], showscale=True,
        colorbar=dict(title="€", thickness=14), text=[[("" if np.isnan(v) else fnum(v, 2, lang)) for v in r] for r in grid],
        texttemplate="%{text}", hovertemplate="WACC %{x} · g %{y}<br>€ %{z:.2f}<extra></extra>", xgap=2, ygap=2))
    fig.add_shape(type="rect", x0=1.5, x1=2.5, y0=1.5, y1=2.5, line=dict(color=NAVY, width=3))
    fig.update_layout(title=t["c_sens"], xaxis_title=t["wacc"], yaxis_title=t["g"], **{**BASE, "height": 400})
    fig.update_yaxes(autorange="reversed")
    return fig
