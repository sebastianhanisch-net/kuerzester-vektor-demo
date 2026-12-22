"""Kürzesten Vektor aufzählen: was kostet der Beweis? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück 3 der Linie „Gitterreduktion erklärt“. Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import kvk_constants as C
import kvk_eingefroren as FZ
import kvk_evaluation as V
import kvk_live as LV
from kvk_layout import dunkles_design, kopf_css
from kvk_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from kvk_visualization import baumbild, bkzbild, schaetzungsbild, stufenbild, verhaeltnisbild

st.set_page_config(page_title="Kürzesten Vektor aufzählen – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner="Zähle die Knoten …")
def _baum(a, m, t, basis_wahl, radius_wahl):
    return LV.baum(a, m, t, basis_wahl, radius_wahl)


@st.cache_data(show_spinner="Rechne die Instanzen …")
def _reduktion(t, n, seed):
    return LV.reduktion(t, n, seed)


@st.cache_data(show_spinner="Rechne die Instanzen …")
def _falle(t, n, delta_text, seed):
    return LV.falle(t, n, delta_text, seed)


@st.cache_data(show_spinner="Rechne die Instanzen …")
def _schaetzung(t, n, seed):
    return LV.schaetzung(t, n, seed)


@st.cache_data(show_spinner=False)
def _schaetzung_einzel(a, m, t):
    return LV.schaetzung_einzel(a, m, t)


@st.cache_data(show_spinner="Rechne BKZ …")
def _bkz(t, beta_max, n, seed):
    return LV.bkz_vergleich(t, beta_max, n, seed)


def _dataframe(zeilen):
    st.dataframe(zeilen, hide_index=True, width="stretch")


def _g(text):
    """Dezimalzahl mit Komma für Ausgaben."""
    return V.zahl(text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in kvk_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🔍 Kürzesten Vektor aufzählen: was kostet der Beweis?")
st.markdown(
    """
Der **kürzeste Vektor** eines **Gitters** (alle ganzzahligen Kombinationen der Basisvektoren) lässt sich exakt durch **Aufzählen** finden: man durchsucht eine Kugel
um den Nullpunkt, Ebene für Ebene, und zählt die besuchten **Knoten** (Teilvektoren, deren Teilabstand in die Kugel passt). Wie viele Knoten das sind, hängt stark von der
**Basis** ab, nicht nur vom Gitter. Die Demo misst das an den **Spektraltest-Gittern** von Zufallsgeneratoren (RANDU und andere) und an erfundenen Zufalls-Gittern der
Determinante m = 2³¹ − 1.

**Kern in zwei Sätzen:** Die Basis der Definition enthält den Vektor (m, 0, …, 0); bei Zufalls-Multiplikatoren ist sie schon ab t = 4 nicht mehr in 200 000 Knoten aufzählbar (bei a = m − 1 dagegen fast reduziert), und nach LLL ist die Aufzählung in der Messreihe bis t = 28 machbar.
LLL selbst liefert den kürzesten Vektor aber nur teilweise, und die stärkere Reduktion BKZ spart erst ab t = 28 in den meisten Instanzen Knoten, in den gemessenen Fällen (t = 24 und 28) in diesem Code aber keine Zeit.
Stück 3 der Linie Gitterreduktion erklärt: Stück 2 zeigt LLL, Stück 4 fragt nach einem Ziel statt dem Nullpunkt.
"""
)

with st.expander("So funktioniert die Aufzählung", expanded=True):
    st.markdown(
        """
1. **Ebenen.** Zur Basis b₁ … b_t gehören die Gram-Schmidt-Längen ‖b*₁‖ … ‖b*_t‖. Ein Gitterpunkt x₁·b₁ + … + x_t·b_t wird von hinten aufgebaut: erst x_t, dann x_(t−1), und so weiter.
   Nach dem Festlegen von x_k … x_t hat der **Teilvektor** einen Teilabstand² zum Nullpunkt, der mit jeder Ebene nur wächst.
2. **Radius.** Ein Teilvektor mit Teilabstand² größer als R² kann nicht zu einem Gitterpunkt im Radius gehören; sein Ast wird abgeschnitten. Bei **festem Radius** ist R² = λ₁², die Länge² des kürzesten
   Vektors: das ist, was man zum Beweis braucht. Beim **sinkenden Radius** startet R² bei |b₁|² und sinkt auf jeden besseren Fund.
3. **Knoten.** Gezählt wird jeder Teilvektor mit Teilabstand² ≤ R², auch die Null-Teilvektoren am Kopf (ein einziger kürzester Vektor gibt daher mindestens t + 1 Knoten; es sind t + 1, wenn er die erste Basiszeile ist), nur die obere Hälfte (x und −x zählen einmal).
   Wird das Limit erreicht, ist jede Zahl eine **Untergrenze** („≥“); Faktoren daraus heißen „mindestens“.
4. **Warum die Basis zählt.** Je kürzer und rechtwinkliger die Basis, desto früher überschreiten die Teilabstände den Radius. Die Basis der Definition eines Spektraltest-Gitters enthält den Vektor (m, 0, …, 0)
   der Länge 2³¹ − 1; ihre Gram-Schmidt-Längen fallen kaum, und die Kugel enthält sehr viele Teilvektoren.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Abschnitt 1: Aufzählungsbaum**")
    gen_wahl = st.selectbox("Generator", C.GENERATOR_OPTIONEN, key="gen_wahl", help="Spektraltest-Gitter des Generators x → a·x mod m; „eigenes a“ rechnet mit m = 2³¹ − 1.")
    a_text = st.text_input("Eigenes a (nur bei „eigenes a“)", key="a_frei", disabled=gen_wahl != "eigenes a", help="Natürliche Zahl von 1 bis m − 1 = 2 147 483 646.")
    t_baum = st.slider("Dimension t", *bounds("t_baum"), key="t_baum", help="Anzahl der Folgenglieder je Tupel.")
    basis_wahl = st.selectbox("Basis", C.BASIS_OPTIONEN, key="basis_wahl", help="Welche Basis des Gitters aufgezählt wird; der Vergleich läuft immer gegen die Basis der Definition.")
    radius_wahl = st.radio("Radius", C.RADIUS_OPTIONEN, key="radius_wahl", horizontal=True,
                           help="fest: R² = λ₁² (was zum Beweis nötig ist). sinkend: Start bei |b₁|² der gewählten Basis, sinkt auf jeden besseren Fund.")
    st.markdown("**Abschnitt 2 bis 4: Zufalls-Multiplikatoren (m = 2³¹ − 1)**")
    t_fam = st.select_slider("Dimension t", C.T_FAMILIE_OPTIONEN, key="t_fam", help="Live bis t = 24; die Tabellen bis t = 28 beziehungsweise 32 sind eingefroren.")
    n_inst = st.slider("Instanzen", *bounds("inst_n"), key="inst_n", help="Wie viele Zufalls-Multiplikatoren live gerechnet werden (die Basis der Definition nur an den ersten vier).")
    delta_wahl = st.select_slider("δ der LLL-Reduktion (Abschnitt 3)", C.DELTA_OPTIONEN, key="delta_wahl", help="Parameter der Lovász-Bedingung; die Vorgabe der Linie ist 99/100.")
    seed = st.number_input("Zufalls-Seed der Instanzen", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neue Instanzen generieren", width="stretch", on_click=randomize_seed)
    st.markdown("**Abschnitt 5: BKZ**")
    t_bkz = st.select_slider("Dimension t (BKZ)", C.T_BKZ_OPTIONEN, key="t_bkz", help="Live bis t = 20; darüber nur die eingefrorene Reihe.")
    beta_max = st.select_slider("Blockgröße β bis", C.BETA_OPTIONEN, key="beta_max", help="β = 2 ist das reine LLL; verglichen wird mit β = 4 (und 8).")
    inst_bkz = st.slider("Instanzen (BKZ)", *bounds("inst_bkz"), key="inst_bkz", help="Wie viele Instanzen für den BKZ-Vergleich live gerechnet werden.")

sync_query_params({
    "gen_wahl": gen_wahl, "a_frei": a_text, "t_baum": int(t_baum), "basis_wahl": basis_wahl, "radius_wahl": radius_wahl, "t_fam": int(t_fam), "inst_n": int(n_inst),
    "delta_wahl": delta_wahl, "seed_input": int(seed), "t_bkz": int(t_bkz), "beta_max": int(beta_max), "inst_bkz": int(inst_bkz),
})

# --- Abschnitt 1: Aufzählungsbaum ------------------------------------------------------------------------------------------------------------

st.markdown("## 🌳 Der Aufzählungsbaum")
a_gen, m_gen, name_gen, fehler_gen = LV.generator_aus_wahl(gen_wahl, a_text)
if fehler_gen:
    st.error(fehler_gen)
    kind, text = "info", "Kein Generator: das Feld „eigenes a“ prüfen."
else:
    res = _baum(a_gen, m_gen, int(t_baum), basis_wahl, radius_wahl)
    gew, geg = res["gewaehlt"], res["gegeben"]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(f"Knoten ({basis_wahl})", V.knoten_text(gew["knoten"], gew["abgebrochen"]))
    m2.metric("Knoten (Basis der Definition)", V.knoten_text(geg["knoten"], geg["abgebrochen"]))
    m3.metric("ν_t² = λ₁² (kürzester Vektor)", V.zahl(res["lam2"]) + ("+" if res["wahr_abgebrochen"] else ""))
    m4.metric("Ebenenabstand 1/ν_t", V.zahl(res["abstand"], 4))
    s_text = "" if res["S"] is None else f"; Spektraltest-Wert S_t = ν_t²/(γ_t·m^(2/t)) = {V.zahl(res['S'], 5 if res['S'] < 0.01 else 3)} (höchstens 1)"
    st.caption(
        f"Generator {name_gen}: m = {V.zahl(m_gen)}, a = {V.zahl(a_gen)}. Ein kürzester Vektor {tuple(res['vektor'])} (bis auf das Vorzeichen; bei mehreren gleich kurzen wird einer gezeigt) mit Länge² {V.zahl(res['lam2'])}{s_text}. "
        f"Vektoren im Radius (obere Hälfte): {gew['vektoren']}. Limit: {V.zahl(res['limit'])} Knoten, Knoten Nummer {V.zahl(res['limit'] + 1)} bricht ab."
    )
    st.plotly_chart(baumbild(gew, geg, basis_wahl, res["limit"]), width="stretch", key="bild_baum")
    kind, text = V.verdict_baum(name_gen, int(t_baum), basis_wahl, radius_wahl, gew, geg, res["limit"], res["wahr_abgebrochen"])
st.markdown("### ❓ Kernfrage: Wie viel spart die Reduktion bei diesem Gitter?")
getattr(st, kind)(text)
with st.expander("Warum RANDU in drei Dimensionen so kurz ist (Beweis von Hand)"):
    st.markdown(
        """
RANDU hat a = 2¹⁶ + 3 und m = 2³¹. Dann ist (a − 3)² = 2³², also durch 2³¹ teilbar, und daher a² ≡ 6a − 9 (mod 2³¹). Der Vektor **(9, −6, 1)** erfüllt 9 − 6a + a² ≡ 0 (mod 2³¹) und
liegt im dualen Gitter; seine Länge² ist 81 + 36 + 1 = 118. Jeder Vektor mit Länge² ≤ 118 hat Einträge vom Betrag höchstens 10 (11² = 121), die Aufzählung im Kasten findet nur ±(9, −6, 1).
Folge: 9x − 6y + z liegt für x, y, z in [0, 1) im Intervall (−6, 10), also in den 15 ganzen Werten −5 … 9: alle Punkte (x, y, z) der Folge liegen auf nur 15 Ebenen. In t = 2 ist RANDU unauffällig
(ν₂² = 2 147 221 514, S₂ = 0,866): die Tabelle ν_t und S_t je Generator gehört zu Stück 1.
        """
    )

st.markdown("---")

# --- Abschnitt 2: Reduktion --------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: Was spart die Reduktion?")
lim_geg = C.LIMIT_GEGEBEN_LIVE[int(t_fam)]
st.caption(
    f"Zufalls-Multiplikator a in 2 … m − 2, m = 2³¹ − 1, t = {t_fam}, {n_inst} Instanzen live (Zufalls-Seed {int(seed)}); Knoten = FEST (Radius λ₁² aus der Aufzählung auf der LLL(99/100)-Basis). "
    f"Die Basis der Definition und die Größenreduktion nur an den ersten {C.GEGEBEN_INST_MAX} Instanzen mit Limit {V.zahl(lim_geg)}; LLL-Stufen mit Limit {V.zahl(C.LIMIT_REDUZIERT_LIVE)}."
)
red = _reduktion(int(t_fam), int(n_inst), int(seed))
zus = red["zusammenfassung"]
if zus:
    st.plotly_chart(stufenbild(zus, {k: v for k, v in LV.STUFEN_NAMEN.items() if k != "bkz10"}), width="stretch", key="bild_stufen")
    _dataframe([
        {"Stufe": LV.STUFEN_NAMEN[st_], "Median der Knoten": V.knoten_text(zus[st_]["median"], zus[st_]["untergrenze"]), "am Limit": f"{zus[st_]['abgebrochen']} von {zus[st_]['n']}",
         "größter Wert": V.knoten_text(zus[st_]["max"], zus[st_]["abgebrochen"] > 0)}
        for st_ in LV.STUFEN if st_ in zus
    ])
kind, text = V.verdict_reduktion(int(t_fam), zus, red["ausgelassen"], lim_geg)
getattr(st, kind)(text)
if red["ausgelassen"]:
    st.caption(f"{red['ausgelassen']} Instanz(en) ausgelassen: die Aufzählung des kürzesten Vektors erreichte das Limit von {V.zahl(C.LIMIT_WAHR_LIVE)} Knoten.")

st.markdown("**Eingefrorene Messreihe** (Knoten FEST, Median; Limit 200 000 für die Basis der Definition und die Größenreduktion, 2 000 000 für die übrigen Stufen):")
_dataframe(FZ.knoten_tabelle())
st.caption(FZ.knoten_fussnote())
st.markdown("**Wie stark wirkt δ?** Quotient der Mediane der Knoten, LLL(3/4) durch LLL(99/100), in derselben Messreihe:")
_dataframe(FZ.delta_tabelle())
st.caption("Eine zweite Messreihe mit anderen Instanzen kann einen anderen Faktor geben; der Faktor gilt für diese Familie und diese Instanzen, nicht allgemein.")

st.markdown("---")

# --- Abschnitt 3: Findet LLL den kürzesten Vektor? ----------------------------------------------------------------------------------------------

st.subheader("🔬 Falle: Findet LLL den kürzesten Vektor?")
fa = _falle(int(t_fam), int(n_inst), delta_wahl, int(seed))
st.caption(
    f"Zufalls-Multiplikatoren, m = 2³¹ − 1, t = {t_fam}, δ = {delta_wahl}, {n_inst} Instanzen (Zufalls-Seed {int(seed)}). Ein Treffer heißt: |b₁|² der LLL-Basis ist gleich λ₁² aus der Aufzählung."
)
if fa["zeilen"]:
    c1, c2 = st.columns(2)
    c1.metric("erster Vektor ist ein kürzester", f"{fa['gleich']} von {fa['n']}")
    c2.metric("größtes ‖b₁‖/λ₁", V.zahl(fa["groesstes"], 3))
    st.plotly_chart(verhaeltnisbild(fa["zeilen"], delta_wahl), width="stretch", key="bild_verhaeltnis")
kind, text = V.verdict_falle(int(t_fam), delta_wahl, fa["n"], fa["gleich"], fa["laenger"], fa["ausgelassen"], fa["groesstes"])
getattr(st, kind)(text)
st.markdown("**Eingefrorene Messreihe:** Instanzen, in denen der erste Vektor der LLL-Basis ein kürzester Vektor ist (20 Zufalls-Seeds, Instanzen aller Seeds zusammen):")
_dataframe(FZ.anteil_tabelle())
st.caption(FZ.anteil_fussnote())

st.markdown("---")

# --- Abschnitt 4: Schätzen oder zählen? -------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: Schätzen oder zählen?")
st.caption(
    "Die Gaußsche Heuristik schätzt die Zahl der Knoten aus den Gram-Schmidt-Längen der LLL(99/100)-Basis und dem Radius λ₁², ohne zu zählen. "
    f"Live bis t = 16 (hier t = {t_fam}); die Zählung ist die FEST-Aufzählung mit Limit {V.zahl(C.LIMIT_REDUZIERT_LIVE)}."
)
if int(t_fam) <= 16:
    sch = _schaetzung(int(t_fam), int(n_inst), int(seed))
    if sch["zeilen"]:
        st.plotly_chart(schaetzungsbild(sch["zeilen"]), width="stretch", key="bild_schaetzung")
    gm, k_gm = sch["gmittel"]
    kind, text = V.verdict_schaetzung(int(t_fam), gm, k_gm, len(sch["zeilen"]))
else:
    kind, text = "info", f"Für t = {t_fam} wird live nicht geschätzt (t ≤ 16); die eingefrorene Reihe unten zeigt t = 16 bis 28."
getattr(st, kind)(text)
st.markdown("**Eingefrorene Messreihe:** Schätzung ÷ gezählt, geometrisches Mittel über die Instanzen mit mindestens 50 gezählten Knoten (LLL(99/100)-Basis):")
_dataframe(FZ.schaetzung_tabelle())
if not fehler_gen:
    es = _schaetzung_einzel(a_gen, m_gen, int(t_baum))
    kind, text = V.verdict_schaetzung_einzel(name_gen, int(t_baum), es["geschaetzt"], es["gezaehlt"], es["abgebrochen"])
    st.markdown("**Gegenfall: der Generator aus Abschnitt 1**")
    getattr(st, kind)(text)

st.markdown("---")

# --- Abschnitt 5: BKZ -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Falle: BKZ lohnt ab Dimension x?")
bk = _bkz(int(t_bkz), int(beta_max), int(inst_bkz), int(seed))
st.caption(
    f"Zufalls-Multiplikatoren, m = 2³¹ − 1, t = {t_bkz}, {inst_bkz} Instanzen (Zufalls-Seed {int(seed)}). Je Blockgröße β: Blockknoten der BKZ-Reduktion (Dimension ≤ β) plus Aufzählknoten (Dimension t, Radius λ₁²); "
    "die beiden Einheiten sind verschieden teuer und stehen getrennt; nur für den Gewinner (Summe) zählt ein Blockknoten wie ein Aufzählknoten. β = 2 ist das reine LLL(99/100)."
)
if bk["zeilen"]:
    st.plotly_chart(bkzbild(bk["betas"], bk["zeilen"]), width="stretch", key="bild_bkz")
kind, text = V.verdict_bkz(int(t_bkz), bk["betas"], bk["zusammenfassung"], bk["ausgelassen"])
getattr(st, kind)(text)
st.markdown("**Eingefrorene Messreihe** (Median der Summe aus Block- und Aufzählknoten; β nachträglich je Zelle als bester von mehreren Werten gewählt):")
_dataframe(FZ.bkz_tabelle())
st.markdown("**Wanduhr** (Reduktion plus Aufzählung zusammen, Median über die Instanzen, Mittel aus 3 Wiederholungen, belasteter Rechner, nur dieser Python-Code):")
_dataframe(FZ.zeit_tabelle())
st.caption(FZ.bkz_fussnote())

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wo steht es |
|---|---|---|
| **Die Zahlen gelten für alle Gitter.** | Alles stammt aus erfundenen Zufalls-Multiplikatoren mit m = 2³¹ − 1 (oberhalb von t = 10 ein reines Zufallsgitter, kein benannter Generator) und aus eigenem Python-Code; kein fplll, BKZ ohne Pruning. | Abschnitt 2, 5 |
| **Reduktion macht die Aufzählung schnell.** | Das gilt für die Basis der Definition (ein Vektor der Länge m); bei einer schon guten Basis (a = m − 1) bringt sie wenig. | Abschnitt 1 |
| **LLL findet den kürzesten Vektor.** | Nur teilweise, und der Anteil sinkt mit t; in t = 4 bis 8 liefert er ihn meist. | Abschnitt 3 |
| **Die Gaußsche Heuristik schätzt die Knoten.** | In diesen Messreihen trifft sie bei den Zufalls-Gittern, wo λ₁ nahe am Gauß-Radius liegt; bei RANDU (t = 3) und a = m − 1 (t = 8) liegt λ₁ weit darunter und sie versagt (Deutung: wegen des kurzen Vektors, nicht getrennt gemessen). | Abschnitt 4 |
| **BKZ lohnt ab Dimension x.** | In Knoten gewinnt BKZ erst ab t = 24 in einzelnen Instanzen (2 von 8) und ab t = 28 in den meisten (5 von 6); in Zeit in den gemessenen Fällen (t = 24 und 28, β = 4 und 8, dieser Python-Code) nie. Die Zahlen stehen auf 4 bis 8 Instanzen. | Abschnitt 5 |
    """
)

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(
        """
* Alle Instanzen sind erfunden; die Zahlen beschreiben diese Familien, keine Anwendung. Der Zufalls-Multiplikator a liegt gleichverteilt in 2 … m − 2.
* Die Reihe bis t = 28 (BKZ bis t = 32) ist eingefroren; live gilt t ≤ 24 und für BKZ t ≤ 20 mit β ≤ 8. Die Basis der Definition wird live nur an den ersten vier Instanzen mit einem Knotenlimit gerechnet.
* Der kürzeste Vektor kommt aus der Aufzählung auf der LLL(99/100)-Basis (live) beziehungsweise auf der BKZ-10-Basis mit Gegenprobe von der LLL-Basis (eingefroren); Instanzen über dem Knotenlimit werden gemeldet und nicht mitgezählt.
* Gleitkomma-Gram-Schmidt dient nur der Auswahl in der Aufzählung; jeder Gitterpunkt und jeder Abstand² wird ganzzahlig nachgerechnet.
* Die Wanduhr gilt für diesen Python-Code auf einem belasteten Rechner; auf der Streamlit-Cloud ist sie nicht gemessen.
* t > 32, andere Moduln (2⁶¹ − 1), Pruning und fplll sind nicht gemessen. Eine Deutung („weil …“) ist als Deutung gekennzeichnet, nicht gemessen.
        """
    )

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist eine Basis $b_1, \dots, b_t$ eines Gitters $\Lambda$ (alle ganzzahligen Kombinationen); gesucht ist ein Vektor $v \in \Lambda \setminus \{0\}$ mit kleinster Länge $\lambda_1 = \min \|v\|$.
$b_i^*$ sind die Gram-Schmidt-Vektoren, $\mu_{ij} = \langle b_i, b_j^*\rangle / \|b_j^*\|^2$, $r_i = \|b_i^*\|^2$.

| Symbol | Bedeutung |
|---|---|
| $a, m$ | Multiplikator und Modul des Generators $x \mapsto a x \bmod m$ |
| $t$ | Dimension des Tupels |
| $\Lambda_t^*(a,m)$ | duales Gitter $\{s \in \mathbb{Z}^t : s_1 + s_2 a + \dots + s_t a^{t-1} \equiv 0 \pmod m\}$, Determinante $m$ |
| $\nu_t$ | $\lambda_1$ dieses Gitters; die Ebenen des Generators haben den Abstand $1/\nu_t$ |
| $\gamma_t$ | Hermite-Konstante (Quadratnorm), bis $t = 8$ bekannt |
| $S_t$ | $\nu_t^2 / (\gamma_t\, m^{2/t})$, höchstens 1 |

**Basis der Definition.** $(m, 0, \dots, 0)$ und $(-a^i \bmod m,\, 0, \dots, 1, \dots, 0)$ mit der 1 an Stelle $i+1$ für $i = 1, \dots, t-1$.

**Aufzählung.** Für $x = (x_k, \dots, x_t)$ ist der Teilabstand $\sum_{i \ge k} (x_i + \sum_{j > i} \mu_{ji} x_j)^2\, r_i$. Ein **Knoten** ist ein Teilvektor mit Teilabstand $\le R^2$. Fest: $R^2 = \lambda_1^2$.
Sinkend: Start bei $\|b_1\|^2$, danach der beste gefundene Abstand².

**Gaußsche Heuristik.** Geschätzte Knoten der Ebene $k$ (die letzten $k$ Richtungen): $\tfrac12 \cdot V_k R^k / \prod_{i > t-k} \sqrt{r_i}$ mit dem Volumen $V_k$ der $k$-dimensionalen Einheitskugel; die Summe über $k = 1, \dots, t$.

**BKZ-β.** Im Block $[k, k+\beta)$ den kürzesten Vektor der Projektion $\pi_k$ aufzählen; ist er kürzer als $\delta \cdot \|b_k^*\|$, wird er (über eine Euklid-Ergänzung unimodular) vor die Basis des Blocks gesetzt und danach LLL angewendet.

**Literatur** (nicht am Original geprüft; Lesestufe Kurzfassung beziehungsweise Gedächtnis; vor einer Veröffentlichung prüfen): U. Fincke, M. Pohst, Math. of Computation 44 (1985), 463–471; C. P. Schnorr, M. Euchner,
Math. Programming 66 (1994), 181–199; G. Marsaglia, Proc. Nat. Acad. Sci. 61 (1968), 25–28 (Ebenen von Kongruenzgeneratoren); D. E. Knuth, The Art of Computer Programming, Bd. 2, Abschnitt 3.3.4 (Spektraltest).
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html). "
    "Teil der Linie Gitterreduktion erklärt."
)
