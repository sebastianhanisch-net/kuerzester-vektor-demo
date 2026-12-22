"""Messläufe der Demo (einmal gerechnet, Rohausgabe nach `tools/roh_<lauf>.json` und `tools/ausgabe_<lauf>.txt`; `erzeuge_eingefroren.py` macht daraus
`kvk_eingefroren.json`; `kvk_eingefroren.py --check` rechnet eine kleine Auswahl neu und vergleicht).

Aufruf (Test-venv, aus dem Demo-Ordner):  python -X utf8 -B tools/messen.py <lauf> < /dev/null
Läufe:
  spektral     benannte Generatoren: ν_t², Vektor, S_t (RANDU, NR-LCG, MINSTD, Mini-RANDU; t = 2 … 10)
  gegenfaelle  RANDU t = 3, 5, 6; a = 2, 3, m − 1 (t = 8): Basis der Definition gegen LLL(99/100), dazu Gaußsche Heuristik
  knoten       Knoten der Aufzählung (FEST) je Reduktionsstufe, t = 4 … 28, Zufalls-Multiplikatoren, Seed 10 300 000
  anteil       Anteil der Instanzen, in denen die LLL-Basis den kürzesten Vektor liefert: 20 Zufalls-Seeds ab 10 310 000
  bkz          Reiter BKZ: Blockgröße β gegen Summe aus Block- und Aufzählknoten, t = 16 … 32, Seed 10 300 001
  zeit         Wanduhr: Reduktion plus Aufzählung (β = 2, 4, 8), t = 24 und 28, Seed 10 300 002, 3 Wiederholungen (belasteter Rechner)
  voreinst     Voreinstellungen V3 bis V6 an 20 Zufalls-Seeds ab 10 320 000 (Verdikt-Funktionen der App)
Zählregel, Zähleinheiten und Radius stehen im Kopf von `kvk_enum.py`; jeder Messlauf rechnet mit δ = 99/100, wo nichts anderes steht.
Die Prüfungen am Ende (`GESAMT: n Prüfungen, m Fehler`) sind Kongruenzproben jedes kürzesten Vektors und Gegenproben von zwei Basen.
"""

import json
import math
import statistics
import sys
import time
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import kvk_bkz as K  # noqa: E402
import kvk_constants as C  # noqa: E402
import kvk_enum as E  # noqa: E402
import kvk_live as LV  # noqa: E402
import kvk_lll as L  # noqa: E402
import kvk_schaetzung as SCH  # noqa: E402
import kvk_spektral as S  # noqa: E402

T_KNOTEN = (4, 8, 16, 20, 24, 28)
N_KNOTEN = {4: 20, 8: 20, 16: 20, 20: 12, 24: 12, 28: 8}
T_ANTEIL = (4, 8, 12, 16, 20, 24)
N_ANTEIL = {4: 20, 8: 20, 12: 20, 16: 20, 20: 12, 24: 8}
BKZ_PLAN = {16: ([2, 4, 8, 12, 16], 12), 20: ([2, 4, 6, 8, 12, 16, 20], 10), 24: ([2, 4, 8, 12, 16, 20], 8), 28: ([2, 4, 8, 12, 16, 20, 24], 6), 32: ([2, 4, 8, 12, 16, 24], 4)}
GEGEBEN_GRENZE = 4          # „gegeben“ und Größenreduktion nur an den ersten 4 Instanzen je Zelle (Rechenzeit)
GEHT_FEHLER = {"n": 0, "fehler": 0}


def pruefe(bedingung, text):
    GEHT_FEHLER["n"] += 1
    if not bedingung:
        GEHT_FEHLER["fehler"] += 1
        print("FEHLER:", text, flush=True)


def speichern(lauf, wert):
    (WURZEL / "tools" / f"roh_{lauf}.json").write_text(json.dumps(wert, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")


def wahrheit_bkz(B0, a, m, beta=10):
    """λ₁² aus der Aufzählung auf der BKZ-β-Basis (sinkender Radius), Gegenprobe von der LLL(99/100)-Basis (wo bezahlbar), Kongruenzprobe des Vektors."""
    bkz = K.bkz(B0, min(beta, len(B0)))
    e = E.aufzaehlen(bkz.basis, modus="loes", limit=20_000_000)
    if e.abgebrochen:
        return None, bkz
    best = e.bester
    lam2 = int(best[1]) if best is not None and best[1] < S.norm2(bkz.basis[0]) else S.norm2(bkz.basis[0])
    vec = E.gittervektor(bkz.basis, best[0]) if best is not None and best[1] < S.norm2(bkz.basis[0]) else tuple(bkz.basis[0])
    pruefe(S.kongruent(vec, a, m) and S.norm2(vec) == lam2, f"Kongruenz/Norm a={a} t={len(B0)}")
    red = L.lll(B0, (99, 100)).basis
    g = E.aufzaehlen(red, modus="loes", limit=3_000_000)
    if not g.abgebrochen:
        lam_g = int(g.bester[1]) if g.bester is not None and g.bester[1] < S.norm2(red[0]) else S.norm2(red[0])
        pruefe(lam_g == lam2, f"Gegenprobe a={a} t={len(B0)}: {lam2} gegen {lam_g}")
    return lam2, bkz


def med(xs):
    return statistics.median(xs) if xs else None


# --------------------------------------------------------------------------------------------------------------------------------- spektral
def lauf_spektral():
    erg = {}
    for name in ("RANDU", "NR-LCG", "MINSTD", "Mini-RANDU"):
        a, m = C.GENERATOR_WERTE.get(name) or S.GENERATOREN[name]
        erg[name] = {}
        for t in range(2, 11):
            z = S.spektral_zeile(a, m, t)
            pruefe(z["kongruent"], f"Kongruenz {name} t={t}")
            erg[name][str(t)] = {"nu2": z["nu2"], "vektor": list(z["vektor"]), "S": z["S"], "abstand": z["abstand"]}
            print(f"{name:11s} t={t:2d} nu2={z['nu2']:>12d} S={'-' if z['S'] is None else f'{z['S']:.4g}':>8s} v={z['vektor']}", flush=True)
    speichern("spektral", erg)


# --------------------------------------------------------------------------------------------------------------------------------- gegenfaelle
def lauf_gegenfaelle():
    erg = {"randu": {}, "fest": {}}
    for t in (3, 4, 5, 6):
        a, m = 65539, 1 << 31
        B0 = S.dual_basis(a, m, t)
        lam2, _, ab = LV.wahrheit(B0)
        pruefe(not ab, f"RANDU t={t} Wahrheit")
        geg = LV.fest(B0, lam2, C.LIMIT_GEGEBEN_FROZEN)
        red = LV.basis_stufe(B0, "lll99")
        z = LV.fest(red, lam2, C.LIMIT_REDUZIERT_FROZEN)
        est = SCH.geschaetzte_knoten(K.gso_ganz(red)[1], lam2)
        erg["randu"][str(t)] = {"lam2": lam2, "gegeben": geg["knoten"], "gegeben_abgebrochen": geg["abgebrochen"], "lll99": z["knoten"], "schaetzung": est}
        print(f"RANDU t={t}: lam2={lam2} gegeben {geg['knoten']}{'+' if geg['abgebrochen'] else ''} lll99 {z['knoten']} Schätzung {est:.5g}", flush=True)
    for name, a in (("2", 2), ("3", 3), ("m-1", C.M31 - 1)):
        t = 8
        B0 = S.dual_basis(a, C.M31, t)
        lam2, _, ab = LV.wahrheit(B0)
        pruefe(not ab, f"a={name} Wahrheit")
        geg = LV.fest(B0, lam2, C.LIMIT_GEGEBEN_FROZEN)
        gr = LV.fest(LV.basis_stufe(B0, "groesse"), lam2, C.LIMIT_GEGEBEN_FROZEN)
        red = LV.basis_stufe(B0, "lll99")
        z = LV.fest(red, lam2, C.LIMIT_REDUZIERT_FROZEN)
        est = SCH.geschaetzte_knoten(K.gso_ganz(red)[1], lam2)
        erg["fest"][name] = {"lam2": lam2, "gegeben": geg["knoten"], "gegeben_abgebrochen": geg["abgebrochen"], "groesse": gr["knoten"], "lll99": z["knoten"], "schaetzung": est}
        print(f"a={name} t=8: lam2={lam2} gegeben {geg['knoten']}{'+' if geg['abgebrochen'] else ''} groesse {gr['knoten']} lll99 {z['knoten']} Schätzung {est:.5g}", flush=True)
    speichern("gegenfaelle", erg)


# --------------------------------------------------------------------------------------------------------------------------------- knoten
def zeile_knoten(a, t, nr):
    m = C.M31
    B0 = S.dual_basis(a, m, t)
    lam2, bkz = wahrheit_bkz(B0, a, m)
    if lam2 is None:
        return {"a": a, "abbruch": True}
    z = {"a": a, "lam2": lam2, "stufen": {}}
    r75, r99 = L.lll(B0, (3, 4)), L.lll(B0, (99, 100))
    z["vert75"], z["vert99"], z["bkz10_block"] = r75.vertauschungen, r99.vertauschungen, bkz.blockknoten
    basen = {"gegeben": B0, "groesse": L.groessenreduktion(B0), "lll75": r75.basis, "lll99": r99.basis, "bkz10": bkz.basis}
    for st, basis in basen.items():
        if st in ("gegeben", "groesse"):
            if nr >= GEGEBEN_GRENZE:
                continue
            lim = C.LIMIT_GEGEBEN_FROZEN
        else:
            lim = C.LIMIT_REDUZIERT_FROZEN
        f = LV.fest(basis, lam2, lim)
        zz = {"knoten": f["knoten"], "abgebrochen": f["abgebrochen"], "b1_2": S.norm2(basis[0])}
        if st in ("lll75", "lll99", "bkz10"):
            zz["loes"] = LV.sinkend(basis, lim)["knoten"]
        if st == "lll99":
            zz["schaetzung"] = SCH.geschaetzte_knoten(K.gso_ganz(basis)[1], lam2)
        z["stufen"][st] = zz
    return z


def lauf_knoten():
    erg = {}
    for t in T_KNOTEN:
        n = N_KNOTEN[t]
        t0 = time.time()
        zeilen = [zeile_knoten(a, t, nr) for nr, a in enumerate(LV.multiplikatoren(C.MESS_SEED_KNOTEN, n))]
        erg[str(t)] = zeilen
        gut = [z for z in zeilen if "stufen" in z]
        print(f"\n[t={t}] {len(gut)} von {n} Instanzen ({time.time() - t0:.0f} s)", flush=True)
        for st in LV.STUFEN:
            vs = [z["stufen"][st] for z in gut if st in z["stufen"]]
            if not vs:
                continue
            kn = [v["knoten"] for v in vs]
            print(f"  {st:8s} Median {med(kn):>10} abgebrochen {sum(v['abgebrochen'] for v in vs)}/{len(vs)} Max {max(kn)}", flush=True)
        speichern("knoten", erg)


# --------------------------------------------------------------------------------------------------------------------------------- anteil
def lauf_anteil():
    erg = {}
    for t in T_ANTEIL:
        n = N_ANTEIL[t]
        t0 = time.time()
        zellen = {"99/100": [], "3/4": []}
        for s in range(20):
            seed = C.MESS_SEED_ANTEIL + s
            gleich = {"99/100": 0, "3/4": 0}
            maxv = {"99/100": 1.0, "3/4": 1.0}
            gesamt = 0
            for a in LV.multiplikatoren(seed, n):
                B0 = S.dual_basis(a, C.M31, t)
                lam2, bkz = wahrheit_bkz(B0, a, C.M31)
                if lam2 is None:
                    continue
                gesamt += 1
                for key, delta in (("99/100", (99, 100)), ("3/4", (3, 4))):
                    b1 = S.norm2(L.lll(B0, delta).basis[0])
                    pruefe(b1 >= lam2, f"b1 kürzer als λ₁? t={t} a={a}")
                    gleich[key] += int(b1 == lam2)
                    maxv[key] = max(maxv[key], math.sqrt(b1 / lam2))
            for key in zellen:
                zellen[key].append({"seed": seed, "gleich": gleich[key], "n": gesamt, "max": maxv[key]})
        erg[str(t)] = zellen
        for key in zellen:
            g = sum(z["gleich"] for z in zellen[key])
            nn = sum(z["n"] for z in zellen[key])
            print(f"t={t:2d} δ={key:7s}: {g}/{nn}, je Seed {min(z['gleich'] / z['n'] for z in zellen[key]):.2f} … {max(z['gleich'] / z['n'] for z in zellen[key]):.2f}, "
                  f"größtes ‖b₁‖/λ₁ {max(z['max'] for z in zellen[key]):.3f}  ({time.time() - t0:.0f} s)", flush=True)
        speichern("anteil", erg)


# --------------------------------------------------------------------------------------------------------------------------------- bkz
def lauf_bkz():
    erg = {}
    for t, (betas, n) in BKZ_PLAN.items():
        t0 = time.time()
        zeilen = []
        for a in LV.multiplikatoren(C.MESS_SEED_BKZ, n):
            B0 = S.dual_basis(a, C.M31, t)
            lam2, _ = wahrheit_bkz(B0, a, C.M31, beta=betas[-1])
            if lam2 is None:
                print("  (λ₁ abgebrochen)", flush=True)
                continue
            z = {"a": a, "lam2": lam2, "beta": {}}
            for beta in betas:
                t1 = time.perf_counter()
                if beta <= 2:
                    basis, block = L.lll(B0, (99, 100)).basis, 0
                else:
                    res = K.bkz(B0, beta, knoten_limit=1_000_000)
                    basis, block = res.basis, res.blockknoten
                t2 = time.perf_counter()
                f = LV.fest(basis, lam2, 1_000_000)
                t3 = time.perf_counter()
                schaetz = SCH.geschaetzte_knoten(K.gso_ganz(basis)[1], lam2) if f["abgebrochen"] else None
                z["beta"][str(beta)] = {"block": block, "fest": f["knoten"], "abgebrochen": f["abgebrochen"], "summe": block + f["knoten"],
                                       "schaetzung_statt_abbruch": schaetz, "sek_reduktion": t2 - t1, "sek_aufzaehlung": t3 - t2}
            zeilen.append(z)
        erg[str(t)] = {"betas": betas, "zeilen": zeilen}
        print(f"\n[t={t}] {len(zeilen)} Instanzen ({time.time() - t0:.0f} s)", flush=True)
        for beta in betas:
            sums = [z["beta"][str(beta)]["summe"] for z in zeilen]
            print(f"  β={beta:2d}: Median Summe {med(sums)}, Block-Median {med([z['beta'][str(beta)]['block'] for z in zeilen])}, "
                  f"FEST-Median {med([z['beta'][str(beta)]['fest'] for z in zeilen])}, am Limit {sum(z['beta'][str(beta)]['abgebrochen'] for z in zeilen)}", flush=True)
        gew = [min(z["beta"], key=lambda b: (z["beta"][b]["summe"], int(b))) for z in zeilen]
        print("  Gewinner je Instanz:", gew, flush=True)
        speichern("bkz", erg)


# --------------------------------------------------------------------------------------------------------------------------------- zeit
def lauf_zeit():
    erg = {}
    for t in (24, 28):
        zeilen = []
        for a in LV.multiplikatoren(C.MESS_SEED_ZEIT, 6):
            B0 = S.dual_basis(a, C.M31, t)
            lam2, _, ab = LV.wahrheit(B0, 5_000_000)
            if ab:
                continue
            je = {}
            for beta in (2, 4, 8):
                reps = []
                for _ in range(3):
                    t1 = time.perf_counter()
                    basis = L.lll(B0, (99, 100)).basis if beta == 2 else K.bkz(B0, beta).basis
                    t2 = time.perf_counter()
                    E.aufzaehlen(basis, R2=lam2, modus="fest", limit=2_000_000)
                    t3 = time.perf_counter()
                    reps.append((t2 - t1, t3 - t2))
                je[str(beta)] = reps
            zeilen.append({"a": a, "lam2": lam2, "beta": je})
        erg[str(t)] = zeilen
        for beta in (2, 4, 8):
            ges = [sum(r[0] + r[1] for r in z["beta"][str(beta)]) / 3 for z in zeilen]
            spanne = [max(r[0] + r[1] for r in z["beta"][str(beta)]) - min(r[0] + r[1] for r in z["beta"][str(beta)]) for z in zeilen]
            red = [sum(r[0] for r in z["beta"][str(beta)]) / 3 for z in zeilen]
            print(f"t={t} β={beta}: Reduktion plus Aufzählung Median {med(ges):.3f} s (Wiederholungsspanne höchstens {max(spanne):.3f} s), davon Reduktion {med(red):.3f} s", flush=True)
    speichern("zeit", erg)


# --------------------------------------------------------------------------------------------------------------------------------- voreinst
def lauf_voreinst():
    import kvk_evaluation as V

    erg = {}
    erg["V3"] = []
    for s in range(20):
        seed = C.MESS_SEED_VOREIN + s
        r = LV.reduktion(8, 8, seed)
        art, text = V.verdict_reduktion(8, r["zusammenfassung"], r["ausgelassen"], C.LIMIT_GEGEBEN_LIVE[8])
        erg["V3"].append({"seed": seed, "art": art, "zusammenfassung": r["zusammenfassung"]})
        print(f"V3 seed {seed}: {text[:100]}", flush=True)
    erg["V4"], erg["V5"] = [], []
    for s in range(20):
        seed = C.MESS_SEED_VOREIN + s
        for key, t in (("V4", 16), ("V5", 4)):
            r = LV.falle(t, 20, "99/100", seed)
            erg[key].append({"seed": seed, "gleich": r["gleich"], "laenger": r["laenger"], "n": r["n"], "groesstes": r["groesstes"]})
        print(f"V4/V5 seed {seed}: t=16 länger {erg['V4'][-1]['laenger']}/{erg['V4'][-1]['n']}; t=4 länger {erg['V5'][-1]['laenger']}/{erg['V5'][-1]['n']}", flush=True)
    erg["V6"] = []
    for s in range(20):
        seed = C.MESS_SEED_VOREIN + s
        r = LV.bkz_vergleich(20, 8, 10, seed)
        erg["V6"].append({"seed": seed, "lll_gewinnt": r["zusammenfassung"]["lll_gewinnt"], "n": r["zusammenfassung"]["n"]})
        print(f"V6 seed {seed}: β=2 gewinnt in {r['zusammenfassung']['lll_gewinnt']}/{r['zusammenfassung']['n']}", flush=True)
    speichern("voreinst", erg)


LAEUFE = {"spektral": lauf_spektral, "gegenfaelle": lauf_gegenfaelle, "knoten": lauf_knoten, "anteil": lauf_anteil, "bkz": lauf_bkz, "zeit": lauf_zeit, "voreinst": lauf_voreinst}

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else ""
    if name not in LAEUFE:
        print("Läufe:", ", ".join(LAEUFE))
        sys.exit(2)
    t0 = time.time()
    LAEUFE[name]()
    print(f"\nGESAMT: {GEHT_FEHLER['n']} Prüfungen, {GEHT_FEHLER['fehler']} Fehler ({time.time() - t0:.0f} s)")
