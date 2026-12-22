"""Rechnungen der App und der Messläufe: Instanzen, Reduktionsstufen, Aufzählung (FEST/sinkend), Gaußsche Heuristik, BKZ-Vergleich.

Alle Instanzen sind **erfunden**: der Zufalls-Multiplikator a liegt gleichverteilt in 2 … m − 2 (SplitMix64, `kvk_rng`), m = 2³¹ − 1 (prim). Die j-te Instanz
eines Zufalls-Seeds hat in jeder Dimension t denselben Multiplikator. Die Wahrheit λ₁² kommt aus der Aufzählung (sinkender Radius), nie aus LLL.

Zähleinheiten: **Aufzählknoten** (`kvk_enum`), **Blockknoten** (`kvk_bkz`), LLL-Vertauschungen werden nie in Knoten umgerechnet.
Jeder Messlauf der Demo rechnet mit δ = 99/100, wo nicht ausdrücklich ein anderes δ genannt ist.
"""

import statistics

import kvk_bkz as K
import kvk_constants as C
import kvk_enum as E
import kvk_lll as L
import kvk_schaetzung as SCH
import kvk_spektral as S
from kvk_rng import SplitMix64

STUFEN = ("gegeben", "groesse", "lll75", "lll99", "bkz10")
STUFEN_NAMEN = {
    "gegeben": "Basis der Definition", "groesse": "nur Größenreduktion", "lll75": "LLL 3/4", "lll99": "LLL 99/100", "bkz10": "BKZ-10",
}
BASIS_ZU_STUFE = {"Basis der Definition": "gegeben", "nur Größenreduktion": "groesse", "LLL 3/4": "lll75", "LLL 99/100": "lll99"}
DELTA_WERTE = {"3/4": (3, 4), "9/10": (9, 10), "99/100": (99, 100)}


def multiplikatoren(seed, anzahl, m=C.M31):
    """Die ersten `anzahl` Zufalls-Multiplikatoren a in 2 … m − 2 des Zufalls-Seeds."""
    rng = SplitMix64(int(seed))
    return [2 + rng.below(m - 3) for _ in range(int(anzahl))]


def basis_stufe(B0, stufe):
    """Die Basis der Stufe: gegeben (Basis der Definition), groesse (nur |μ| ≤ 1/2), lll75, lll99 oder bkz10 (Blockgröße 10 oder t, wenn kleiner)."""
    if stufe == "gegeben":
        return [list(r) for r in B0]
    if stufe == "groesse":
        return L.groessenreduktion(B0)
    if stufe == "lll75":
        return L.lll(B0, (3, 4)).basis
    if stufe == "lll99":
        return L.lll(B0, (99, 100)).basis
    if stufe == "bkz10":
        return K.bkz(B0, min(10, len(B0))).basis
    raise ValueError(f"unbekannte Stufe {stufe}")


def fest(basis, R2, limit):
    """FEST-Aufzählung mit Radius² R2 (= λ₁²): Rückgabe als Wörterbuch (Knoten, abgebrochen, Knoten je Ebene, Vektoren im Radius)."""
    erg = E.aufzaehlen(basis, R2=R2, modus="fest", limit=limit)
    return {"knoten": erg.knoten, "abgebrochen": erg.abgebrochen, "ebenen": list(erg.knoten_ebene), "vektoren": len(erg.kandidaten)}


def sinkend(basis, limit):
    """Sinkender Radius (Startradius |b₁|² der Basis): Rückgabe wie `fest`; `vektoren` ist die Zahl der am Ende gehaltenen Gleichstandsvektoren."""
    erg = E.aufzaehlen(basis, modus="loes", limit=limit)
    return {"knoten": erg.knoten, "abgebrochen": erg.abgebrochen, "ebenen": list(erg.knoten_ebene), "vektoren": len(erg.kandidaten)}


def wahrheit(B0, limit=C.LIMIT_WAHR_LIVE):
    """λ₁² (ganz) der Basis B0 aus der Aufzählung auf der LLL(99/100)-Basis. Rückgabe (λ₁², Vektor, abgebrochen); bei Abbruch ist λ₁² nur eine obere Schranke."""
    lam2, vec, _, abbr = S.kuerzester(B0, limit)
    return lam2, vec, abbr


def hermite_s(lam2, m, t):
    return S.s_wert(lam2, m, t)


# --- Experiment 1: der Aufzählungsbaum --------------------------------------------------------------------------------------------------
def generator_aus_wahl(wahl, a_text):
    """(a, m, Name, Fehlertext): die Wahl der Seitenleiste als Zahlenpaar; „eigenes a“ mit m = 2³¹ − 1, a in 1 … m − 1."""
    if wahl in C.GENERATOR_WERTE:
        a, m = C.GENERATOR_WERTE[wahl]
        return a, m, wahl, None
    text = str(a_text).strip().replace(" ", "")
    if not text.isdigit() or len(text) > C.A_FREI_MAX_ZIFFERN:
        return None, None, "eigenes a", f"a muss eine natürliche Zahl mit höchstens {C.A_FREI_MAX_ZIFFERN} Ziffern sein."
    a = int(text)
    if not 1 <= a <= C.M31 - 1:
        return None, None, "eigenes a", f"a muss zwischen 1 und m − 1 = {C.M31 - 1} liegen (m = 2³¹ − 1)."
    return a, C.M31, f"a = {a}", None


def baum(a, m, t, basis_wahl, radius_wahl, limit=C.LIMIT_BAUM):
    """Experiment 1: Aufzählungsbaum in der gewählten Basis und, zum Vergleich, in der Basis der Definition (gleicher Radius, gleiches Limit)."""
    B0 = S.dual_basis(a, m, t)
    lam2, vec, wahr_abbr = wahrheit(B0, C.LIMIT_WAHR_LIVE)
    stufe = BASIS_ZU_STUFE[basis_wahl]
    basis = basis_stufe(B0, stufe)
    if radius_wahl == "fest":
        gew = fest(basis, lam2, limit)
        geg = gew if stufe == "gegeben" else fest(B0, lam2, limit)
    else:
        gew = sinkend(basis, limit)
        geg = gew if stufe == "gegeben" else sinkend(B0, limit)
    return {
        "a": a, "m": m, "t": t, "lam2": lam2, "vektor": vec, "abstand": 1.0 / lam2 ** 0.5, "S": S.s_wert(lam2, m, t), "wahr_abgebrochen": wahr_abbr,
        "stufe": stufe, "gewaehlt": gew, "gegeben": geg, "limit": limit, "kongruent": S.kongruent(vec, a, m),
        "b1_gewaehlt": S.norm2(basis[0]),
    }


# --- gemeinsame Messzelle ---------------------------------------------------------------------------------------------------------------
def median(werte):
    return statistics.median(werte) if werte else None


def knoten_zeile(a, m, t, stufen, limit_gegeben, limit_reduziert, wahr_limit=C.LIMIT_WAHR_LIVE, mit_loes=False):
    """Eine Instanz (a, m, t): λ₁² und die FEST-Knoten der gewünschten Stufen. Rückgabe None, wenn die Wahrheit nicht bestimmt werden konnte."""
    B0 = S.dual_basis(a, m, t)
    lam2, vec, abbr = wahrheit(B0, wahr_limit)
    if abbr:
        return None
    zeile = {"a": a, "lam2": lam2, "stufen": {}}
    for st in stufen:
        basis = basis_stufe(B0, st)
        lim = limit_gegeben if st in ("gegeben", "groesse") else limit_reduziert
        z = fest(basis, lam2, lim)
        z["b1_2"] = S.norm2(basis[0])
        if mit_loes and st not in ("gegeben", "groesse"):
            z["loes"] = sinkend(basis, lim)["knoten"]
        zeile["stufen"][st] = z
    return zeile


# --- Experiment 2: was spart die Reduktion? -------------------------------------------------------------------------------------------
def reduktion(t, n_inst, seed):
    """Live: Basis der Definition und Größenreduktion an den ersten GEGEBEN_INST_MAX Instanzen (Limit LIMIT_GEGEBEN_LIVE), LLL 3/4 und LLL 99/100 an allen."""
    zeilen, ausgelassen = [], 0
    for j, a in enumerate(multiplikatoren(seed, n_inst)):
        stufen = ("gegeben", "groesse", "lll75", "lll99") if j < C.GEGEBEN_INST_MAX else ("lll75", "lll99")
        z = knoten_zeile(a, C.M31, t, stufen, C.LIMIT_GEGEBEN_LIVE[t], C.LIMIT_REDUZIERT_LIVE)
        if z is None:
            ausgelassen += 1
        else:
            zeilen.append(z)
    return {"t": t, "zeilen": zeilen, "ausgelassen": ausgelassen, "zusammenfassung": zusammenfassung(zeilen)}


def zusammenfassung(zeilen):
    """Je Stufe: Median der Knoten, Zahl der Instanzen am Limit, Zahl der Instanzen. Mit abgebrochenen Werten ist der Median eine Untergrenze (`untergrenze`)."""
    erg = {}
    for st in STUFEN:
        vals = [z["stufen"][st] for z in zeilen if st in z["stufen"]]
        if not vals:
            continue
        k = sum(1 for v in vals if v["abgebrochen"])
        erg[st] = {"median": median([v["knoten"] for v in vals]), "abgebrochen": k, "n": len(vals), "max": max(v["knoten"] for v in vals),
                   # die abgebrochenen Werte stehen oben in der Sortierung: der Median enthält einen von ihnen, wenn k ≥ n − ⌊n/2⌋ (dann nur Untergrenze)
                   "untergrenze": k >= len(vals) - len(vals) // 2}
    return erg


# --- Experiment 3: findet LLL den kürzesten Vektor? ---------------------------------------------------------------------------------------
def falle(t, n_inst, delta_text, seed):
    """Live: Anteil der Instanzen, in denen die LLL(δ)-Basis den kürzesten Vektor als ersten Vektor hat, und das größte ‖b₁‖/λ₁."""
    delta = DELTA_WERTE[delta_text]
    gleich = laenger = ausgelassen = 0
    groesstes = 1.0
    zeilen = []
    for a in multiplikatoren(seed, n_inst):
        B0 = S.dual_basis(a, C.M31, t)
        lam2, _, abbr = wahrheit(B0)
        if abbr:
            ausgelassen += 1
            continue
        b1 = S.norm2(L.lll(B0, delta).basis[0])
        verh = (b1 / lam2) ** 0.5
        if b1 == lam2:
            gleich += 1
        else:
            laenger += 1
        groesstes = max(groesstes, verh)
        zeilen.append({"a": a, "lam2": lam2, "b1_2": b1, "verhaeltnis": verh})
    return {"t": t, "delta": delta_text, "n": gleich + laenger, "gleich": gleich, "laenger": laenger, "ausgelassen": ausgelassen, "groesstes": groesstes, "zeilen": zeilen}


# --- Experiment 4: schätzen oder zählen? ------------------------------------------------------------------------------------------------
def schaetzung_instanz(B0, lam2, limit=C.LIMIT_REDUZIERT_LIVE):
    """Gaußsche Heuristik gegen die gezählten FEST-Knoten in der LLL(99/100)-Basis von B0."""
    basis = basis_stufe(B0, "lll99")
    r = K.gso_ganz(basis)[1]
    z = fest(basis, lam2, limit)
    return {"geschaetzt": SCH.geschaetzte_knoten(r, lam2), "gezaehlt": z["knoten"], "abgebrochen": z["abgebrochen"]}


def schaetzung(t, n_inst, seed):
    """Live (t ≤ 16): je Instanz Schätzung und Zählung; das geometrische Mittel von Schätzung ÷ Zählung nur über Instanzen mit mindestens
    SCHAETZUNG_MIN_KNOTEN gezählten Knoten ohne Abbruch."""
    zeilen = []
    for a in multiplikatoren(seed, n_inst):
        B0 = S.dual_basis(a, C.M31, t)
        lam2, _, abbr = wahrheit(B0)
        if abbr:
            continue
        zeilen.append(schaetzung_instanz(B0, lam2))
    return {"t": t, "zeilen": zeilen, "gmittel": geometrisches_mittel_verhaeltnis(zeilen)}


def geometrisches_mittel_verhaeltnis(zeilen):
    """(Geometrisches Mittel von geschätzt ÷ gezählt, Zahl der Instanzen) über Zeilen mit gezählt ≥ SCHAETZUNG_MIN_KNOTEN und ohne Abbruch; sonst (None, 0)."""
    import math

    vs = [z["geschaetzt"] / z["gezaehlt"] for z in zeilen if not z["abgebrochen"] and z["gezaehlt"] >= C.SCHAETZUNG_MIN_KNOTEN and z["geschaetzt"] > 0]
    if not vs:
        return None, 0
    return math.exp(sum(math.log(v) for v in vs) / len(vs)), len(vs)


# --- Experiment 5: BKZ lohnt ab Dimension x? --------------------------------------------------------------------------------------------
def bkz_zeile(a, m, t, betas, limit_fest=C.LIMIT_REDUZIERT_LIVE, limit_block=C.LIMIT_BLOCK, wahr_limit=C.LIMIT_WAHR_LIVE):
    """Eine Instanz: je Blockgröße β Blockknoten, FEST-Knoten (Radius λ₁²) und deren Summe. β = 2 ist das reine LLL(99/100) ohne Blockknoten.
    Rückgabe None, wenn die Wahrheit nicht bestimmt werden konnte."""
    B0 = S.dual_basis(a, m, t)
    lam2, _, abbr = wahrheit(B0, wahr_limit)
    if abbr:
        return None
    zeile = {"a": a, "lam2": lam2, "beta": {}}
    for beta in betas:
        if beta <= 2:
            basis, blockkn = L.lll(B0, (99, 100)).basis, 0
        else:
            res = K.bkz(B0, beta, knoten_limit=limit_block)
            basis, blockkn = res.basis, res.blockknoten
        z = fest(basis, lam2, limit_fest)
        zeile["beta"][beta] = {"block": blockkn, "fest": z["knoten"], "abgebrochen": z["abgebrochen"], "summe": blockkn + z["knoten"]}
    return zeile


def gewinner(zeile):
    """Blockgröße mit der kleinsten Summe aus Block- und Aufzählknoten; bei Gleichstand gewinnt die kleinere Blockgröße (β = 2 zuerst)."""
    return min(zeile["beta"], key=lambda b: (zeile["beta"][b]["summe"], b))


def bkz_vergleich(t, beta_max, n_inst, seed):
    """Live: β = 2 (reines LLL) und die BKZ-Blockgrößen 4 … beta_max (4 und 8) an n_inst Instanzen."""
    betas = [2] + [b for b in C.BETA_OPTIONEN if b <= beta_max]
    zeilen, ausgelassen = [], 0
    for a in multiplikatoren(seed, n_inst):
        z = bkz_zeile(a, C.M31, t, betas)
        if z is None:
            ausgelassen += 1
        else:
            zeilen.append(z)
    return {"t": t, "betas": betas, "zeilen": zeilen, "ausgelassen": ausgelassen, "zusammenfassung": bkz_zusammenfassung(betas, zeilen)}


def bkz_zusammenfassung(betas, zeilen):
    """Median der Summen je β; Zahl der Instanzen, in denen β = 2 gewinnt (kleinste oder gleiche Summe) und in denen ein β > 2 strikt gewinnt."""
    med = {b: median([z["beta"][b]["summe"] for z in zeilen]) for b in betas}
    lll_gewinnt = sum(1 for z in zeilen if gewinner(z) == 2)
    return {"median": med, "lll_gewinnt": lll_gewinnt, "n": len(zeilen), "bkz_gewinnt": len(zeilen) - lll_gewinnt}


def schaetzung_einzel(a, m, t):
    """Schätzung gegen Zählung für ein benanntes Gitter (der Generator aus Abschnitt 1): LLL(99/100)-Basis, Radius λ₁²."""
    B0 = S.dual_basis(a, m, t)
    lam2, _, abbr = wahrheit(B0)
    z = schaetzung_instanz(B0, lam2)
    z["wahr_abgebrochen"] = abbr
    return z
