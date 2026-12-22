"""Plotly-Figuren der Demo. Alle Achsen fest (`fixedrange`), damit Touch-Scrollen auf der Seite nicht am Diagramm hängen bleibt."""


import plotly.graph_objects as go

import kvk_constants as C


def _fest(fig, **kw):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10), legend=dict(orientation="h", y=-0.25), height=340, **kw)
    return fig


def baumbild(gew, geg, name_gew, limit):
    """Knoten je Ebene (Ebene 0 = Blätter) für die gewählte Basis und die Basis der Definition, logarithmische Achse."""
    ebenen = list(range(len(gew["ebenen"])))
    fig = go.Figure()
    fig.add_trace(go.Bar(x=ebenen, y=geg["ebenen"], name="Basis der Definition", marker_color=C.COLOR_GEGEBEN))
    if gew is not geg:
        fig.add_trace(go.Bar(x=ebenen, y=gew["ebenen"], name=name_gew, marker_color=C.COLOR_REDUZIERT))
    titel = "Knoten je Ebene (Ebene 0 = Blätter)"
    if geg["abgebrochen"] or gew["abgebrochen"]:
        titel += f"; Abbruch bei Knoten {limit + 1}: alle Zahlen sind Untergrenzen"
    fig.update_layout(title=dict(text=titel, font=dict(size=13)), barmode="group")
    fig.update_xaxes(title_text="Ebene", dtick=1)
    fig.update_yaxes(title_text="Knoten (logarithmisch)", type="log")
    return _fest(fig)


def stufenbild(zus, stufen_namen):
    """Median der Knoten je Reduktionsstufe (logarithmisch); bei Abbruch ist der Balken eine Untergrenze und steht mit „≥“ da."""
    xs, ys, txt, farben = [], [], [], []
    for st, name in stufen_namen.items():
        if st in zus:
            z = zus[st]
            xs.append(name)
            ys.append(max(z["median"], 1))
            txt.append(("≥ " if z["untergrenze"] else "") + f"{z['median']:,.0f}".replace(",", "."))
            farben.append(C.COLOR_GEGEBEN if st in ("gegeben", "groesse") else C.COLOR_REDUZIERT)
    fig = go.Figure(go.Bar(x=xs, y=ys, text=txt, textposition="outside", marker_color=farben, cliponaxis=False))
    fig.update_layout(title=dict(text="Median der Knoten je Reduktionsstufe", font=dict(size=13)))
    fig.update_yaxes(title_text="Knoten (logarithmisch)", type="log")
    return _fest(fig)


def verhaeltnisbild(zeilen, delta_text):
    """‖b₁‖/λ₁ je Instanz (sortiert); 1 heißt: der erste Vektor ist ein kürzester."""
    werte = sorted(z["verhaeltnis"] for z in zeilen)
    fig = go.Figure(go.Scatter(x=list(range(1, len(werte) + 1)), y=werte, mode="markers", marker=dict(size=9, color=C.COLOR_LINIE), name=f"δ = {delta_text}"))
    fig.add_hline(y=1.0, line_dash="dot", line_color="gray")
    fig.update_layout(title=dict(text="‖b₁‖/λ₁ je Instanz, sortiert (1 = kürzester Vektor gefunden)", font=dict(size=13)), showlegend=False)
    fig.update_xaxes(title_text="Instanz (sortiert)", dtick=2)
    fig.update_yaxes(title_text="‖b₁‖/λ₁", rangemode="tozero")
    return _fest(fig)


def schaetzungsbild(zeilen):
    """Geschätzte gegen gezählte Knoten je Instanz (beide logarithmisch), mit der Diagonale „Schätzung = Zählung“."""
    pts = [(z["gezaehlt"], z["geschaetzt"]) for z in zeilen if z["geschaetzt"] > 0 and z["gezaehlt"] > 0]
    fig = go.Figure()
    if pts:
        lo = min(min(p) for p in pts) / 1.5
        hi = max(max(p) for p in pts) * 1.5
        fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", line=dict(dash="dot", color="gray"), name="Schätzung = Zählung"))
        fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="markers", marker=dict(size=9, color=C.COLOR_LINIE), name="Instanz"))
    fig.update_layout(title=dict(text="Geschätzte gegen gezählte Knoten (je Instanz)", font=dict(size=13)))
    fig.update_xaxes(title_text="gezählt", type="log")
    fig.update_yaxes(title_text="geschätzt", type="log")
    return _fest(fig)


def bkzbild(betas, zeilen):
    """Median von Block- und Aufzählknoten je Blockgröße β (gestapelt, logarithmische Achse)."""
    def med(vals):
        vals = sorted(vals)
        n = len(vals)
        return (vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2) if vals else 0

    block = [med([z["beta"][b]["block"] for z in zeilen]) for b in betas]
    fest = [med([z["beta"][b]["fest"] for z in zeilen]) for b in betas]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[f"β = {b}" for b in betas], y=fest, name="Aufzählknoten (Radius λ₁²)", marker_color=C.COLOR_REDUZIERT))
    fig.add_trace(go.Bar(x=[f"β = {b}" for b in betas], y=block, name="Blockknoten (BKZ)", marker_color=C.COLOR_GEGEBEN))
    fig.update_layout(title=dict(text="Median der Knoten je Blockgröße (β = 2 ist reines LLL)", font=dict(size=13)), barmode="stack")
    fig.update_yaxes(title_text="Knoten (Median je Teil)", type="log")
    return _fest(fig)


def spektralbild(zeilen):
    """ν_t² gegen t für einen Generator (logarithmisch)."""
    fig = go.Figure(go.Scatter(x=[z["t"] for z in zeilen], y=[z["nu2"] for z in zeilen], mode="lines+markers", marker=dict(size=8, color=C.COLOR_LINIE)))
    fig.update_layout(title=dict(text="ν_t² gegen t (kürzester Vektor des dualen Gitters)", font=dict(size=13)), showlegend=False)
    fig.update_xaxes(title_text="t", dtick=1)
    fig.update_yaxes(title_text="ν_t² (logarithmisch)", type="log")
    return _fest(fig)


