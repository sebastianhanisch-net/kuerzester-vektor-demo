"""Erzeugt `kvk_eingefroren.json` aus den Rohdaten der Messläufe (`tools/roh_<lauf>.json`, entstanden mit `tools/messen.py`).

    python erzeuge_eingefroren.py            schreibt die Datei
    python erzeuge_eingefroren.py --check    prüft, dass die Datei genau dem entspricht, was die Rohdaten ergeben (GESAMT: n Prüfungen, m Abweichungen)

Die Aggregation benutzt dieselben Funktionen wie die App (`kvk_live.zusammenfassung`, `kvk_live.geometrisches_mittel_verhaeltnis`): Median, Zahl der Instanzen am Limit,
Untergrenze-Kennzeichen. Gleichstand beim Gewinner einer Instanz: die kleinere Blockgröße gewinnt (β = 2 zuerst).
"""

import json
import statistics
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent
sys.path.insert(0, str(WURZEL))

import kvk_constants as C  # noqa: E402
import kvk_live as LV  # noqa: E402

TOOLS = WURZEL / "tools"
ZIEL = WURZEL / "kvk_eingefroren.json"


def _roh(lauf):
    return json.loads((TOOLS / f"roh_{lauf}.json").read_text(encoding="utf-8"))


def _med(xs):
    return statistics.median(xs) if xs else None


def aggregiere_knoten(roh):
    erg = {}
    for t, zeilen in roh.items():
        gut = [z for z in zeilen if "stufen" in z]
        zus = LV.zusammenfassung(gut)
        z99 = [{"geschaetzt": z["stufen"]["lll99"]["schaetzung"], "gezaehlt": z["stufen"]["lll99"]["knoten"], "abgebrochen": z["stufen"]["lll99"]["abgebrochen"]} for z in gut]
        gm, k = LV.geometrisches_mittel_verhaeltnis(z99)
        erste = gut[0]
        erg[t] = {
            "n": len(gut), "ausgelassen": len(zeilen) - len(gut), "stufen": zus,
            "vert75": _med([z["vert75"] for z in gut]), "vert99": _med([z["vert99"] for z in gut]), "bkz10_block": _med([z["bkz10_block"] for z in gut]),
            "loes_lll99": _med([z["stufen"]["lll99"]["loes"] for z in gut]),
            "schaetzung": {"gmittel": gm, "n": k},
            "stichprobe": {"a": erste["a"], "lam2": erste["lam2"], "lll75": erste["stufen"]["lll75"]["knoten"], "lll99": erste["stufen"]["lll99"]["knoten"]},
        }
    return erg


def aggregiere_anteil(roh):
    erg = {}
    for t, zellen in roh.items():
        erg[t] = {}
        for delta, seeds in zellen.items():
            erg[t][delta] = {
                "gleich": sum(s["gleich"] for s in seeds), "n": sum(s["n"] for s in seeds), "seeds": len(seeds),
                "anteil_min": min(s["gleich"] / s["n"] for s in seeds), "anteil_max": max(s["gleich"] / s["n"] for s in seeds),
                "max_verhaeltnis": max(s["max"] for s in seeds), "seed0_gleich": seeds[0]["gleich"], "seed0_n": seeds[0]["n"],
            }
    return erg


def aggregiere_bkz(roh):
    erg = {}
    for t, z in roh.items():
        betas = [str(b) for b in z["betas"]]
        zeilen = z["zeilen"]
        med_sum = {b: _med([r["beta"][b]["summe"] for r in zeilen]) for b in betas}
        gewinner = {b: 0 for b in betas}
        for r in zeilen:
            gewinner[min(betas, key=lambda b: (r["beta"][b]["summe"], int(b)))] += 1
        bester = min(betas, key=lambda b: (med_sum[b], int(b)))
        erg[t] = {
            "betas": z["betas"], "n": len(zeilen), "median_summe": med_sum,
            "median_block": {b: _med([r["beta"][b]["block"] for r in zeilen]) for b in betas},
            "median_fest": {b: _med([r["beta"][b]["fest"] for r in zeilen]) for b in betas},
            "am_limit": {b: sum(1 for r in zeilen if r["beta"][b]["abgebrochen"]) for b in betas},
            "gewinner": gewinner, "lll_gewinnt": gewinner["2"], "bkz_gewinnt": len(zeilen) - gewinner["2"], "bester_beta": int(bester),
            "stichprobe": {"a": zeilen[0]["a"], "lam2": zeilen[0]["lam2"], "summe4": zeilen[0]["beta"]["4"]["summe"], "summe2": zeilen[0]["beta"]["2"]["summe"]},
        }
    return erg


def aggregiere_zeit(roh):
    erg = {}
    for t, zeilen in roh.items():
        erg[t] = {}
        for b in ("2", "4", "8"):
            ges = [sum(r[0] + r[1] for r in z["beta"][b]) / 3 for z in zeilen]
            red = [sum(r[0] for r in z["beta"][b]) / 3 for z in zeilen]
            spanne = [max(r[0] + r[1] for r in z["beta"][b]) - min(r[0] + r[1] for r in z["beta"][b]) for z in zeilen]
            erg[t][b] = {"gesamt": _med(ges), "reduktion": _med(red), "spanne_max": max(spanne), "n": len(zeilen)}
    return erg


def aggregiere_voreinst(roh):
    v3 = [s["art"] for s in roh["V3"]]
    v4 = [s["laenger"] for s in roh["V4"]]
    v5 = [s["laenger"] for s in roh["V5"]]
    v6 = [s["lll_gewinnt"] for s in roh["V6"]]
    return {
        "V3": {"seeds": len(v3), "unverzichtbar": sum(1 for a in v3 if a == "success")},
        "V4": {"seeds": len(v4), "laenger_min": min(v4), "laenger_max": max(v4), "in_bereich": sum(1 for k in v4 if 1 <= k <= 18), "n": roh["V4"][0]["n"]},
        "V5": {"seeds": len(v5), "laenger_min": min(v5), "laenger_max": max(v5), "n": roh["V5"][0]["n"], "gleich_gesamt": sum(s["gleich"] for s in roh["V5"]), "n_gesamt": sum(s["n"] for s in roh["V5"])},
        "V6": {"seeds": len(v6), "gewinnt_mind7": sum(1 for k in v6 if k >= 7), "min": min(v6), "max": max(v6), "n": roh["V6"][0]["n"]},
    }


def erzeuge():
    daten = {
        "meta": {"m": C.M31, "delta": "99/100", "seeds": {"knoten": C.MESS_SEED_KNOTEN, "bkz": C.MESS_SEED_BKZ, "zeit": C.MESS_SEED_ZEIT, "anteil": C.MESS_SEED_ANTEIL, "voreinst": C.MESS_SEED_VOREIN},
                 "limit_gegeben": C.LIMIT_GEGEBEN_FROZEN, "limit_reduziert": C.LIMIT_REDUZIERT_FROZEN},
        "spektral": _roh("spektral"),
        "gegenfaelle": _roh("gegenfaelle"),
        "knoten": aggregiere_knoten(_roh("knoten")),
        "anteil": aggregiere_anteil(_roh("anteil")),
        "bkz": aggregiere_bkz(_roh("bkz")),
        "zeit": aggregiere_zeit(_roh("zeit")),
    }
    if (TOOLS / "roh_voreinst.json").exists():
        daten["voreinst"] = aggregiere_voreinst(_roh("voreinst"))
    return daten


def _json(daten):
    return json.dumps(daten, indent=1, ensure_ascii=False, sort_keys=True)


if __name__ == "__main__":
    neu = erzeuge()
    if "--check" in sys.argv:
        alt = json.loads(ZIEL.read_text(encoding="utf-8"))
        abw = [k for k in sorted(set(alt) | set(neu)) if _json(alt.get(k)) != _json(neu.get(k))]
        for k in abw:
            print("ABWEICHUNG im Abschnitt:", k)
        print(f"GESAMT: {len(set(alt) | set(neu))} Prüfungen, {len(abw)} Abweichungen")
        sys.exit(1 if abw else 0)
    ZIEL.write_text(_json(neu), encoding="utf-8")
    print("geschrieben:", ZIEL.name, "Abschnitte:", ", ".join(sorted(neu)))
