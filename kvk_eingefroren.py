"""Eingefrorene Messdaten (`kvk_eingefroren.json`): Zugriff, Tabellen für die App und Selbstprüfung.

Die Datei entsteht aus `tools/roh_<lauf>.json` durch `erzeuge_eingefroren.py`; die Rohdaten durch die Läufe in `tools/messen.py` (Mess-Seeds ab 10 300 000, siehe `kvk_constants.py`).
Die App rechnet die schweren Zellen (t = 28, BKZ ab t = 24, die 20 Zufalls-Seeds, die Wanduhr) nicht live, sondern liest sie hier.

`python kvk_eingefroren.py --check` rechnet eine kleine Stichprobe jedes Abschnitts neu und vergleicht sie mit der Datei (GESAMT: n Stichproben geprüft, m Abweichungen)."""

import json
import sys
from pathlib import Path

import kvk_evaluation as V

DATEI = Path(__file__).resolve().parent / "kvk_eingefroren.json"
T_KNOTEN = (4, 8, 16, 20, 24, 28)
T_ANTEIL = (4, 8, 12, 16, 20, 24)
T_BKZ = (16, 20, 24, 28, 32)
_cache = {}


def daten():
    if "d" not in _cache:
        _cache["d"] = json.loads(DATEI.read_text(encoding="utf-8"))
    return _cache["d"]


def knoten_zelle(t):
    return daten()["knoten"][str(t)]


def anteil_zelle(t, delta):
    return daten()["anteil"][str(t)][delta]


def bkz_zelle(t):
    return daten()["bkz"][str(t)]


def zeit_zelle(t, beta):
    return daten()["zeit"][str(t)][str(beta)]


def spektral(name, t):
    return daten()["spektral"][name][str(t)]


def gegenfaelle():
    return daten()["gegenfaelle"]


def voreinst():
    return daten()["voreinst"]


def _stufe_text(zelle, st):
    z = zelle["stufen"].get(st)
    return "–" if z is None else V.knoten_text(z["median"], z["untergrenze"])


def knoten_tabelle():
    """Median der FEST-Knoten je Stufe (Zeilen: t)."""
    zeilen = []
    for t in T_KNOTEN:
        z = knoten_zelle(t)
        zeilen.append({
            "t": t, "Instanzen": z["n"], "Basis der Definition": _stufe_text(z, "gegeben"), "nur Größenreduktion": _stufe_text(z, "groesse"),
            "LLL 3/4": _stufe_text(z, "lll75"), "LLL 99/100": _stufe_text(z, "lll99"), "BKZ-10": _stufe_text(z, "bkz10"),
            "Vertauschungen LLL 99/100": V.med_text(z["vert99"]),
        })
    return zeilen


def knoten_fussnote():
    n = {t: knoten_zelle(t)["n"] for t in T_KNOTEN}
    return (
        f"Zufalls-Multiplikatoren, m = 2³¹ − 1, Zufalls-Seed 10 300 000 (dieselben ersten Multiplikatoren in jeder Zeile), Instanzen je t: {', '.join(f'{n[t]}' for t in T_KNOTEN)}; "
        "die Basis der Definition und die Größenreduktion nur an den ersten 4 Instanzen. „≥“: das Limit wurde erreicht, die Zahl ist eine Untergrenze (in diesen Zeilen in jeder gemessenen Instanz). "
        "Das ist „unreduziert gegen reduziert“ an der ungünstigsten Basis, nicht „Reduktion gegen eine sinnvolle Alternative“. "
        "Der kürzeste Vektor kommt aus der Aufzählung auf der BKZ-10-Basis, Kongruenzprobe jedes Vektors, Gegenprobe von der LLL(99/100)-Basis, wo diese höchstens 3 000 000 Knoten braucht."
    )


def delta_quotient(t):
    z = knoten_zelle(t)
    return z["stufen"]["lll75"]["median"] / z["stufen"]["lll99"]["median"]


def delta_tabelle():
    return [
        {"t": t, "LLL 3/4 (Median)": V.med_text(knoten_zelle(t)["stufen"]["lll75"]["median"]), "LLL 99/100 (Median)": V.med_text(knoten_zelle(t)["stufen"]["lll99"]["median"]),
         "Quotient": V.zahl(delta_quotient(t), 1)}
        for t in T_KNOTEN
    ]


def anteil_tabelle():
    zeilen = []
    for t in T_ANTEIL:
        a, b = anteil_zelle(t, "99/100"), anteil_zelle(t, "3/4")
        zeilen.append({
            "t": t, "δ = 99/100": f"{a['gleich']} von {a['n']}", "je Seed (kleinster bis größter Anteil)": f"{V.zahl(a['anteil_min'])} bis {V.zahl(a['anteil_max'])}",
            "größtes ‖b₁‖/λ₁ (99/100)": V.zahl(a["max_verhaeltnis"], 3), "δ = 3/4": f"{b['gleich']} von {b['n']}", "größtes ‖b₁‖/λ₁ (3/4)": V.zahl(b["max_verhaeltnis"], 3),
        })
    return zeilen


def anteil_fussnote():
    return (
        "20 Zufalls-Seeds ab 10 310 000, je Seed 20 Instanzen (t ≤ 16), 12 (t = 20) beziehungsweise 8 (t = 24). Der Anteil schwankt von Seed zu Seed stark; "
        "ein Anteil aus einer einzelnen Zelle ist nie die Aussage. Der kürzeste Vektor kommt in jeder Instanz aus der Aufzählung auf der BKZ-10-Basis, Gegenprobe von der LLL(99/100)-Basis (wo bezahlbar)."
    )


def _sci(x):
    """Kleine Zahl als „8,6·10⁻⁸“."""
    mant, exp = f"{x:.1e}".split("e")
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{mant.replace('.', ',')}·10{str(int(exp)).translate(sup)}"


def schaetzung_tabelle():
    zeilen = []
    for t in (16, 20, 24, 28):
        s = knoten_zelle(t)["schaetzung"]
        zeilen.append({"t": str(t), "Schätzung ÷ gezählt (geometrisches Mittel)": "–" if s["gmittel"] is None else V.zahl(s["gmittel"]), "Instanzen mit mindestens 50 Knoten": s["n"]})
    g = gegenfaelle()
    r3, m1 = g["randu"]["3"], g["fest"]["m-1"]
    zeilen.append({"t": "3 (RANDU)", "Schätzung ÷ gezählt (geometrisches Mittel)": f"{V.zahl(r3['schaetzung'], 5)} geschätzt gegen {r3['lll99']} gezählt", "Instanzen mit mindestens 50 Knoten": 0})
    zeilen.append({"t": "8 (a = m − 1)", "Schätzung ÷ gezählt (geometrisches Mittel)": f"{_sci(m1['schaetzung'])} geschätzt gegen {m1['lll99']} gezählt", "Instanzen mit mindestens 50 Knoten": 0})
    return zeilen


def bkz_tabelle():
    zeilen = []
    for t in T_BKZ:
        z = bkz_zelle(t)
        b = str(z["bester_beta"])
        zeilen.append({
            "t": t, "Instanzen": z["n"], "Summe β = 2 (Median)": V.med_text(z["median_summe"]["2"]),
            "bester β nach Median": z["bester_beta"], "Summe dort (Median)": V.med_text(z["median_summe"][b]),
            "davon Blockknoten": V.med_text(z["median_block"][b]), "davon Aufzählknoten": V.med_text(z["median_fest"][b]),
            "β = 2 gewinnt": f"{z['lll_gewinnt']} von {z['n']}", "β > 2 gewinnt": f"{z['bkz_gewinnt']} von {z['n']}",
        })
    return zeilen


def zeit_tabelle():
    zeilen = []
    for t in (24, 28):
        for beta in (2, 4, 8):
            z = zeit_zelle(t, beta)
            zeilen.append({"t": t, "β": beta, "Reduktion plus Aufzählung (Median, s)": V.zahl(z["gesamt"], 3), "davon Reduktion (s)": V.zahl(z["reduktion"], 3),
                           "größte Wiederholungsspanne (s)": V.zahl(z["spanne_max"], 3), "Instanzen": z["n"]})
    return zeilen


def bkz_fussnote():
    return (
        "Zufalls-Seed 10 300 001, Instanzen je t: 12, 10, 8, 6, 4 (t = 16, 20, 24, 28, 32); die Siegerzahlen ab t = 24 stehen auf 4 bis 8 Instanzen. Eine Instanz zählt für β = 2, wenn dessen Summe "
        "kleiner oder gleich allen anderen ist. Block- und Aufzählknoten sind verschieden teuer, die Summe zählt sie gleich; die Wanduhr gilt nur für diesen Python-Code."
    )


def _check():
    """Stichprobe neu rechnen. Gibt (geprüft, Abweichungen) zurück."""
    import kvk_constants as C
    import kvk_live as LV
    import kvk_spektral as S

    d = daten()
    geprueft, abweichungen = 0, []

    # 1. benannte Generatoren: ν_t² und Vektor für RANDU t = 3, NR-LCG t = 3, MINSTD t = 3
    for name in ("RANDU", "NR-LCG", "MINSTD"):
        a, m = C.GENERATOR_WERTE.get(name) or S.GENERATOREN[name]
        z = S.spektral_zeile(a, m, 3)
        ref = d["spektral"][name]["3"]
        geprueft += 1
        if z["nu2"] != ref["nu2"] or list(z["vektor"]) != ref["vektor"]:
            abweichungen.append(f"{name} t=3: {z['nu2']} {z['vektor']} gegen Datei {ref['nu2']} {ref['vektor']}")
    # 2. RANDU t = 3: 200 gegen 4 Knoten
    r = d["gegenfaelle"]["randu"]["3"]
    res = LV.baum(65539, 1 << 31, 3, "Basis der Definition", "fest")
    res2 = LV.baum(65539, 1 << 31, 3, "LLL 99/100", "fest")
    geprueft += 1
    if (res["gewaehlt"]["knoten"], res2["gewaehlt"]["knoten"]) != (r["gegeben"], r["lll99"]):
        abweichungen.append(f"RANDU t=3: ({res['gewaehlt']['knoten']}, {res2['gewaehlt']['knoten']}) gegen Datei ({r['gegeben']}, {r['lll99']})")
    # 3. Knotenlauf: erste Instanz bei t = 4, 8 und 16 (LLL-Stufen) und t = 4 (Basis der Definition, am Limit)
    for t in (4, 8, 16):
        a = LV.multiplikatoren(C.MESS_SEED_KNOTEN, 1)[0]
        z = LV.knoten_zeile(a, C.M31, t, ("lll75", "lll99"), 1, C.LIMIT_REDUZIERT_FROZEN)
        ref = d["knoten"][str(t)]["stichprobe"]
        geprueft += 1
        if (z["lam2"], z["stufen"]["lll75"]["knoten"], z["stufen"]["lll99"]["knoten"]) != (ref["lam2"], ref["lll75"], ref["lll99"]):
            abweichungen.append(f"Knoten t={t}: {z['lam2']} {z['stufen']['lll75']['knoten']} {z['stufen']['lll99']['knoten']} gegen Datei {ref}")
    # 4. Anteil: Zufalls-Seed 0 (10 310 000), t = 4 und 8, δ = 99/100
    for t in (4, 8):
        fa = LV.falle(t, 20, "99/100", C.MESS_SEED_ANTEIL)
        ref = d["anteil"][str(t)]["99/100"]
        geprueft += 1
        if (fa["gleich"], fa["n"]) != (ref["seed0_gleich"], ref["seed0_n"]):
            abweichungen.append(f"Anteil t={t} Seed 0: {fa['gleich']} von {fa['n']} gegen Datei {ref['seed0_gleich']} von {ref['seed0_n']}")
    # 5. BKZ-Lauf: erste Instanz bei t = 16, Summen für β = 2 und 4
    a = LV.multiplikatoren(C.MESS_SEED_BKZ, 1)[0]
    z = LV.bkz_zeile(a, C.M31, 16, [2, 4], limit_fest=1_000_000, limit_block=1_000_000, wahr_limit=20_000_000)
    ref = d["bkz"]["16"]["stichprobe"]
    geprueft += 1
    if (z["lam2"], z["beta"][2]["summe"], z["beta"][4]["summe"]) != (ref["lam2"], ref["summe2"], ref["summe4"]):
        abweichungen.append(f"BKZ t=16: {z['lam2']} {z['beta'][2]['summe']} {z['beta'][4]['summe']} gegen Datei {ref}")
    return geprueft, abweichungen


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.path.insert(0, str(DATEI.parent))
        g, ab = _check()
        for z in ab:
            print("ABWEICHUNG:", z)
        print(f"GESAMT: {g} Stichproben geprüft, {len(ab)} Abweichungen")
        sys.exit(1 if ab else 0)
    print("Abschnitte:", ", ".join(sorted(daten())))
