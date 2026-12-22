"""Zahl → Test: jede Zahl, die README und App nennen, steht hier als exakter Wert (Handrechnung, Orakel, Datei) oder als Band (gemessene Reihe).

Die eingefrorenen Reihen stammen aus `tools/messen.py` (Mess-Seeds ab 10 300 000, `kvk_eingefroren.json`); `test_eingefroren.py` rechnet Stichproben der Datei neu.
Bänder sind Messbänder dieser Seeds, keine Schranken: ein Test hier schlägt an, wenn sich eine Aussage der README nach einer neuen Messung ändert."""

import json
import statistics
from pathlib import Path

import pytest

import kvk_constants as C
import kvk_eingefroren as FZ
import kvk_evaluation as V

D = FZ.daten()
SP = D["spektral"]
GF = D["gegenfaelle"]


# --------------------------------------------------------------------------------------------------------------------------- Spektraltest
def test_spektral_namen_generatoren():
    assert SP["RANDU"]["2"]["nu2"] == 2147221514 and round(SP["RANDU"]["2"]["S"], 3) == 0.866
    assert SP["RANDU"]["3"]["nu2"] == 118 and 5.6e-5 < SP["RANDU"]["3"]["S"] < 5.7e-5
    assert [SP["RANDU"][str(t)]["nu2"] for t in range(4, 10)] == [116] * 6 and SP["RANDU"]["10"]["nu2"] == 42
    assert SP["NR-LCG"]["3"]["nu2"] == 2322494 and round(SP["NR-LCG"]["3"]["S"], 3) == 0.698
    assert SP["MINSTD"]["3"]["nu2"] == 408197 and round(SP["MINSTD"]["3"]["S"], 3) == 0.195
    assert SP["Mini-RANDU"]["3"]["nu2"] == 118


def test_spektralwert_s_ist_hoechstens_1_bis_t_8():
    for name, reihe in SP.items():
        for t in range(2, 9):
            assert 0 < reihe[str(t)]["S"] <= 1.0 + 1e-12, (name, t)


# --------------------------------------------------------------------------------------------------------------------------- Gegenfälle und RANDU
def test_randu_knoten_basis_der_definition_gegen_lll():
    r = GF["randu"]
    assert (r["3"]["gegeben"], r["3"]["lll99"]) == (200, 4)
    assert (r["4"]["gegeben"], r["4"]["lll99"]) == (2825, 6)
    assert (r["5"]["gegeben"], r["5"]["lll99"]) == (36215, 11)
    assert r["6"]["gegeben_abgebrochen"] and r["6"]["gegeben"] == C.LIMIT_GEGEBEN_FROZEN + 1 and r["6"]["lll99"] == 16
    assert r["3"]["gegeben"] / r["3"]["lll99"] == 50
    assert [r[str(t)]["lam2"] for t in (3, 4, 5, 6)] == [118, 116, 116, 116]


def test_randu_gaussche_heuristik_versagt_beim_kurzen_vektor():
    assert round(GF["randu"]["3"]["schaetzung"], 5) == 0.00055
    assert GF["randu"]["4"]["schaetzung"] < 0.01 and GF["randu"]["3"]["lll99"] / GF["randu"]["3"]["schaetzung"] > 5000


def test_zufallsfaelle_a2_a3_und_m_minus_1():
    f = GF["fest"]
    assert (f["2"]["lam2"], f["2"]["gegeben"], f["2"]["lll99"]) == (5, 1583, 36)
    assert (f["3"]["gegeben"], f["3"]["lll99"]) == (12651, 36)
    m = f["m-1"]
    assert (m["lam2"], m["gegeben"], m["groesse"], m["lll99"]) == (2, 176, 176, 92)
    assert 8.5e-8 < m["schaetzung"] < 8.7e-8 and 9.0e-10 < m["schaetzung"] / m["lll99"] < 9.8e-10


# --------------------------------------------------------------------------------------------------------------------------- Knoten je Stufe
MEDIANE = {   # t: (Instanzen, LLL 3/4, LLL 99/100, BKZ-10)
    4: (20, 5, 5, 5), 8: (20, 11, 9, 9), 16: (20, 218.5, 143, 135), 20: (12, 1726, 664.5, 500.5), 24: (12, 16714, 2503, 2002), 28: (8, 415622.5, 28331.5, 16326),
}


@pytest.mark.parametrize("t", list(MEDIANE))
def test_knoten_mediane_je_stufe(t):
    n, a, b, c = MEDIANE[t]
    z = FZ.knoten_zelle(t)
    assert z["n"] == n and z["ausgelassen"] == 0
    assert (z["stufen"]["lll75"]["median"], z["stufen"]["lll99"]["median"], z["stufen"]["bkz10"]["median"]) == (a, b, c)
    for st in ("lll75", "lll99", "bkz10"):
        assert z["stufen"][st]["abgebrochen"] == 0                      # die Untergrenzen betreffen nur die Basis der Definition und die Größenreduktion
    for st in ("gegeben", "groesse"):
        assert (z["stufen"][st]["n"], z["stufen"][st]["abgebrochen"], z["stufen"][st]["median"]) == (4, 4, C.LIMIT_GEGEBEN_FROZEN + 1)


def test_reduktion_unverzichtbar_ab_t_4_untergrenze_des_faktors():
    """Basis der Definition: in jeder der 4 Instanzen je t am Limit von 200 000; mindestens Faktor 20 000 bei t = 8 (200 001 ÷ 10, LLL-Median der ersten 4 Instanzen)."""
    roh = json.loads((Path(__file__).resolve().parent.parent / "tools" / "roh_knoten.json").read_text(encoding="utf-8"))
    for t, erwartet in (("8", 10), ("28", 28331.5)):
        erste4 = [x["stufen"]["lll99"]["knoten"] for x in roh[t][:4]]       # dieselben 4 Instanzen wie die Basis der Definition
        assert statistics.median(erste4) == erwartet
    assert V.faktor_mindestens(C.LIMIT_GEGEBEN_FROZEN + 1, 10) == 20000.1
    assert V.faktor_mindestens(C.LIMIT_GEGEBEN_FROZEN + 1, 5) == 40000.2
    assert V.faktor_mindestens(C.LIMIT_GEGEBEN_FROZEN + 1, FZ.knoten_zelle(28)["stufen"]["lll99"]["median"]) == 7.0          # mindestens Faktor 7,0 bei t = 28
    assert all(FZ.knoten_zelle(t)["stufen"]["gegeben"]["abgebrochen"] == 4 for t in FZ.T_KNOTEN)


def test_delta_quotient_waechst_mit_t():
    q = {t: FZ.delta_quotient(t) for t in FZ.T_KNOTEN}
    assert q[4] == 1.0 and 1.1 < q[8] < 1.3 and 1.4 < q[16] < 1.6 and 2.5 < q[20] < 2.7 and 6.6 < q[24] < 6.8 and 14.6 < q[28] < 14.8
    assert [q[t] for t in FZ.T_KNOTEN] == sorted(q.values())


def test_bkz10_spart_gegenueber_lll99_ab_t_16():
    for t in (16, 20, 24, 28):
        s = FZ.knoten_zelle(t)["stufen"]
        assert s["bkz10"]["median"] < s["lll99"]["median"] < s["lll75"]["median"]
    assert FZ.knoten_zelle(28)["stufen"]["bkz10"]["median"] / FZ.knoten_zelle(28)["stufen"]["lll99"]["median"] < 0.6 and 0.57 < FZ.knoten_zelle(28)["stufen"]["bkz10"]["median"] / FZ.knoten_zelle(28)["stufen"]["lll99"]["median"] < 0.59


def test_vertauschungen_lll99_median():
    assert [FZ.knoten_zelle(t)["vert99"] for t in FZ.T_KNOTEN] == [29.5, 108, 426.5, 603.5, 831.5, 946]


# --------------------------------------------------------------------------------------------------------------------------- Anteil: findet LLL den kürzesten Vektor?
ANTEIL = {  # t: (gleich 99/100, n, gleich 3/4)
    4: (396, 400, 320), 8: (373, 400, 233), 12: (343, 400, 165), 16: (278, 400, 88), 20: (142, 240, 37), 24: (84, 160, 13),
}


@pytest.mark.parametrize("t", list(ANTEIL))
def test_anteil_gleich_kuerzester_vektor(t):
    g99, n, g34 = ANTEIL[t]
    a, b = FZ.anteil_zelle(t, "99/100"), FZ.anteil_zelle(t, "3/4")
    assert (a["gleich"], a["n"], b["gleich"], b["n"], a["seeds"]) == (g99, n, g34, n, 20)
    assert b["gleich"] < a["gleich"] and a["anteil_min"] < a["gleich"] / a["n"] < a["anteil_max"]


def test_anteil_sinkt_mit_t_und_schwankt_von_seed_zu_seed():
    for delta in ("99/100", "3/4"):
        a = [FZ.anteil_zelle(t, delta)["gleich"] / FZ.anteil_zelle(t, delta)["n"] for t in FZ.T_ANTEIL]
        assert a == sorted(a, reverse=True)
    z = FZ.anteil_zelle(24, "99/100")
    assert (z["anteil_min"], z["anteil_max"]) == (0.125, 0.75) and FZ.anteil_zelle(4, "99/100")["anteil_max"] == 1.0
    assert 1.2 < FZ.anteil_zelle(16, "99/100")["max_verhaeltnis"] < 1.3 and 2.4 < FZ.anteil_zelle(16, "3/4")["max_verhaeltnis"] < 2.5
    assert FZ.anteil_zelle(4, "99/100")["max_verhaeltnis"] < 1.01 and FZ.anteil_zelle(20, "99/100")["max_verhaeltnis"] < 1.35


# --------------------------------------------------------------------------------------------------------------------------- Schätzen oder zählen
def test_gausssche_heuristik_trifft_die_zufallsgitter():
    erwartet = {16: (0.94, 19), 20: (0.97, 12), 24: (0.99, 12), 28: (1.00, 8)}
    for t, (gm, n) in erwartet.items():
        s = FZ.knoten_zelle(t)["schaetzung"]
        assert s["n"] == n and abs(s["gmittel"] - gm) < 0.005, t
        assert 0.8 <= s["gmittel"] <= 1.25                        # die Schwelle des Verdikts
    assert FZ.knoten_zelle(4)["schaetzung"]["n"] == 0 and FZ.knoten_zelle(8)["schaetzung"]["n"] == 0     # unter 50 Knoten: kein Mittel


# --------------------------------------------------------------------------------------------------------------------------- BKZ
BKZ = {16: (12, 12), 20: (10, 10), 24: (8, 6), 28: (6, 1), 32: (4, 0)}      # t: (Instanzen, davon β = 2 gewinnt)


@pytest.mark.parametrize("t", list(BKZ))
def test_bkz_gewinner_je_t(t):
    n, k = BKZ[t]
    z = FZ.bkz_zelle(t)
    assert (z["n"], z["lll_gewinnt"], z["bkz_gewinnt"]) == (n, k, n - k)
    assert all(v == 0 for v in z["am_limit"].values())


def test_bkz_aussagen_der_readme():
    assert FZ.bkz_zelle(16)["bkz_gewinnt"] == 0 and FZ.bkz_zelle(20)["bkz_gewinnt"] == 0
    assert [FZ.bkz_zelle(t)["bester_beta"] for t in FZ.T_BKZ] == [2, 2, 2, 4, 12]
    m32 = FZ.bkz_zelle(32)["median_summe"]
    assert m32["2"] == 134008.5 and m32["12"] == 81089 and m32["12"] < m32["8"] < m32["4"] < m32["2"] and m32["16"] < m32["4"] and m32["24"] > m32["2"]
    assert FZ.bkz_zelle(32)["gewinner"]["8"] == 3 and FZ.bkz_zelle(32)["gewinner"]["12"] == 1
    m28 = FZ.bkz_zelle(28)["median_summe"]
    assert m28["4"] == 12597.5 and m28["2"] == 13830.5 and 0.9 < m28["4"] / m28["2"] < 0.92
    m16 = FZ.bkz_zelle(16)["median_summe"]
    assert m16["2"] == 175 and m16["4"] == 433.5 and m16["8"] == 1083


def test_blockknoten_und_aufzaehlknoten_stehen_getrennt():
    z = FZ.bkz_zelle(32)
    assert z["median_block"]["12"] == 12092.5 and z["median_fest"]["12"] == 68996.5 and z["median_block"]["2"] == 0


def test_wanduhr_bkz_ist_in_diesem_code_nie_schneller():
    for t in (24, 28):
        z2 = FZ.zeit_zelle(t, 2)["gesamt"]
        for beta in (4, 8):
            z = FZ.zeit_zelle(t, beta)
            assert 4 < z["gesamt"] / z2 < 10, (t, beta)           # 5- bis 9-fach (Messung auf einem belasteten Rechner)
            assert z["reduktion"] > 0.9 * z["gesamt"]              # die Zeit steckt in der Reduktion, nicht in der Aufzählung
    assert all(FZ.zeit_zelle(t, b)["n"] == 6 for t in (24, 28) for b in (2, 4, 8))


# --------------------------------------------------------------------------------------------------------------------------- Voreinstellungen
def test_voreinstellungen_gegen_20_zufalls_seeds():
    v = FZ.voreinst()
    assert v["V3"] == {"seeds": 20, "unverzichtbar": 20}
    assert (v["V4"]["laenger_min"], v["V4"]["laenger_max"], v["V4"]["n"], v["V4"]["in_bereich"]) == (2, 11, 20, 20)
    assert (v["V5"]["laenger_min"], v["V5"]["laenger_max"], v["V5"]["gleich_gesamt"], v["V5"]["n_gesamt"]) == (0, 2, 393, 400)
    assert (v["V6"]["min"], v["V6"]["max"], v["V6"]["gewinnt_mind7"], v["V6"]["n"]) == (9, 10, 20, 10)


def test_preset_hilfetexte_nennen_nur_gemessene_zahlen():
    h = C.PRESET_HELP
    assert "176 gegen 92" in h["V2: Gegenfall a = m − 1"] and "200 Knoten" in h["V1: RANDU in drei Dimensionen"] and "4." in h["V1: RANDU in drei Dimensionen"]
    assert "20 Zufalls-Seeds" in h["V3: Reduktion unverzichtbar (t = 8)"] and "im Median 9 Knoten" in h["V3: Reduktion unverzichtbar (t = 8)"]
    assert "mindestens 2 und höchstens 11" in h["V4: LLL findet nicht immer (t = 16)"] and "0 bis 2 von 20" in h["V5: LLL in t = 4"]
    assert "18 von 20" in h["V6: BKZ lohnt noch nicht (t = 20)"] and "9 von 10" in h["V6: BKZ lohnt noch nicht (t = 20)"]
    assert (FZ.knoten_zelle(8)["stufen"]["lll99"]["median"], FZ.knoten_zelle(8)["stufen"]["gegeben"]["abgebrochen"]) == (9, 4)
