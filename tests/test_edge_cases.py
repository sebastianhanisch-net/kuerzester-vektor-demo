"""Randfälle (DEMO-PLAYBOOK §12): t = 1, a = 1, a = m − 1, m gerade und prim, abgebrochene Aufzählung, Eingabeprüfung „eigenes a“, Zusammenfassungen am Rand."""

import pytest

import kvk_constants as C
import kvk_enum as E
import kvk_live as LV
import kvk_lll as L
import kvk_schaetzung as SCH
import kvk_spektral as S
import oracle_gitter as O


# --------------------------------------------------------------------------------------------------------------------------- Eingabe „eigenes a“
@pytest.mark.parametrize("text", ["", "abc", "0", "-5", "1,5", "2147483647", "2147483648", "9" * 13, "12 3x"])
def test_eigenes_a_ungueltig_gibt_fehlertext(text):
    a, m, name, fehler = LV.generator_aus_wahl("eigenes a", text)
    assert a is None and fehler and name == "eigenes a"


@pytest.mark.parametrize("text,a", [("1", 1), ("2147483646", 2147483646), (" 1103515245 ", 1103515245), ("1 103 515 245", 1103515245)])
def test_eigenes_a_gueltig(text, a):
    erg = LV.generator_aus_wahl("eigenes a", text)
    assert erg[0] == a and erg[1] == C.M31 and erg[3] is None


def test_benannte_generatoren_haben_die_werte_des_plans():
    assert LV.generator_aus_wahl("RANDU", "")[:2] == (65539, 2 ** 31)
    assert LV.generator_aus_wahl("MINSTD", "")[:2] == (16807, 2 ** 31 - 1)
    assert LV.generator_aus_wahl("NR-LCG", "")[:2] == (1664525, 2 ** 32)
    assert LV.generator_aus_wahl("a = m − 1 (Gegenfall)", "")[:2] == (2 ** 31 - 2, 2 ** 31 - 1)


# --------------------------------------------------------------------------------------------------------------------------- Gitter am Rand
def test_dimension_1_gitter_ist_m_mal_z():
    B = S.dual_basis(5, 13, 1)
    assert B == [[13]]
    erg = E.aufzaehlen(B, modus="loes")
    assert S.kuerzester(B)[0] == 169 and erg.knoten >= 1


def test_a_gleich_1_kuerzester_vektor_ist_1_minus1():
    z = S.spektral_zeile(1, C.M31, 5)
    assert z["nu2"] == 2 and S.kongruent(z["vektor"], 1, C.M31)


def test_a_gleich_m_minus_1_ist_deterministisch_und_fast_reduziert():
    r = LV.baum(C.M31 - 1, C.M31, 8, "LLL 99/100", "fest")
    assert r["lam2"] == 2 and r["gegeben"]["knoten"] > r["gewaehlt"]["knoten"] > 1
    r2 = LV.baum(C.M31 - 1, C.M31, 8, "LLL 99/100", "fest")
    assert r == r2                                              # keine Zufallsabhängigkeit: die „21 Zufalls-Seeds“ des Plans ändern nichts


@pytest.mark.parametrize("m", [64, 97, 100, 101, 2 ** 13])
def test_m_gerade_und_prim_liefern_ein_gitter_mit_determinante_m(m):
    for t in (2, 3, 4):
        B = S.dual_basis(5, m, t)
        assert O.det_abs(B) == m and all(S.kongruent(r, 5, m) for r in B)
        assert S.spektral_zeile(5, m, t)["kongruent"]


def test_kasten_voraussetzung_m_groesser_2b_ist_erzwungen():
    """Der Kasten-Orakel-Code verlangt m > 2·⌊√B⌋; zu große B werden abgelehnt, nicht stillschweigend falsch gezählt."""
    with pytest.raises(AssertionError):
        O.box_shortest(5, 13, 3, 1000)


# --------------------------------------------------------------------------------------------------------------------------- Abbruch am Limit
def test_aufzaehlung_am_limit_ist_eine_untergrenze_und_meldet_limit_plus_eins():
    B = S.dual_basis(65539, 2 ** 31, 6)
    erg = E.aufzaehlen(B, R2=116, modus="fest", limit=1000)
    assert erg.abgebrochen and erg.knoten == 1001
    res = LV.baum(65539, 2 ** 31, 6, "Basis der Definition", "fest", limit=1000)
    assert res["gegeben"]["abgebrochen"] and res["gegeben"]["knoten"] == 1001


def test_wahrheit_am_limit_wird_gemeldet_und_nicht_als_wahrheit_verkauft():
    B = S.dual_basis(98765, C.M31, 16)
    lam2, vec, abbr = LV.wahrheit(B, limit=5)
    assert abbr and S.kongruent(vec, 98765, C.M31) and S.norm2(vec) == lam2
    assert LV.knoten_zeile(98765, C.M31, 16, ("lll99",), 10, 10, wahr_limit=5) is None


# --------------------------------------------------------------------------------------------------------------------------- Zufalls-Multiplikatoren
def test_multiplikatoren_sind_deterministisch_im_bereich_und_wachsen_als_praefix():
    a = LV.multiplikatoren(10_300_000, 20)
    assert a == LV.multiplikatoren(10_300_000, 20) and LV.multiplikatoren(10_300_000, 8) == a[:8]
    assert all(2 <= x <= C.M31 - 2 for x in a) and len(set(a)) == 20
    assert LV.multiplikatoren(10_300_001, 20) != a


# --------------------------------------------------------------------------------------------------------------------------- Zusammenfassungen
def _zeile(knoten, abgebrochen=False, st="lll99"):
    return {"stufen": {st: {"knoten": knoten, "abgebrochen": abgebrochen}}}


@pytest.mark.parametrize("n,k,erwartet", [(4, 1, False), (4, 2, True), (5, 2, False), (5, 3, True), (1, 1, True), (1, 0, False), (2, 1, True)])
def test_zusammenfassung_untergrenze_wenn_der_median_ein_abgebrochener_wert_ist(n, k, erwartet):
    zeilen = [_zeile(10 + i) for i in range(n - k)] + [_zeile(200001, True) for _ in range(k)]
    z = LV.zusammenfassung(zeilen)["lll99"]
    assert z["abgebrochen"] == k and z["n"] == n and z["untergrenze"] is erwartet


def test_zusammenfassung_leer():
    assert LV.zusammenfassung([]) == {}


def test_gewinner_bei_gleichstand_gewinnt_die_kleinere_blockgroesse():
    assert LV.gewinner({"beta": {2: {"summe": 10}, 4: {"summe": 10}, 8: {"summe": 9}}}) == 8
    assert LV.gewinner({"beta": {2: {"summe": 10}, 4: {"summe": 10}, 8: {"summe": 10}}}) == 2
    assert LV.gewinner({"beta": {4: {"summe": 10}, 8: {"summe": 10}}}) == 4


def test_bkz_zusammenfassung_zaehlt_gleichstand_fuer_lll():
    zeilen = [{"beta": {2: {"summe": 10}, 4: {"summe": 10}}}, {"beta": {2: {"summe": 12}, 4: {"summe": 9}}}]
    z = LV.bkz_zusammenfassung([2, 4], zeilen)
    assert (z["lll_gewinnt"], z["bkz_gewinnt"], z["n"]) == (1, 1, 2) and z["median"] == {2: 11.0, 4: 9.5}


def test_geometrisches_mittel_nimmt_nur_instanzen_mit_mindestens_50_knoten_ohne_abbruch():
    zeilen = [{"geschaetzt": 100.0, "gezaehlt": 100, "abgebrochen": False}, {"geschaetzt": 400.0, "gezaehlt": 100, "abgebrochen": False},
              {"geschaetzt": 1.0, "gezaehlt": 49, "abgebrochen": False}, {"geschaetzt": 1.0, "gezaehlt": 500, "abgebrochen": True}]
    gm, k = LV.geometrisches_mittel_verhaeltnis(zeilen)
    assert k == 2 and gm == pytest.approx(2.0)              # √(1 · 4)
    assert LV.geometrisches_mittel_verhaeltnis(zeilen[2:]) == (None, 0)
    zeilen[2]["gezaehlt"] = 50
    assert LV.geometrisches_mittel_verhaeltnis(zeilen)[1] == 3          # 50 Knoten zählen mit


def test_schaetzung_nenner_null_zweige():
    assert SCH.geschaetzte_knoten([1.0], 0) == 0.0 and SCH.geschaetzte_knoten([1.0, 1.0], -3) == 0.0       # Radius null oder negativ: keine Knoten, kein log(0)
    assert SCH.geschaetzte_knoten([4.0, 4.0, 4.0], 1) == pytest.approx(SCH.geschaetzte_knoten([4.0, 4.0, 4.0], 1.0))
    assert SCH.geschaetzte_knoten([1.0], 4.0) == pytest.approx(2.0)          # Dimension 1: halbe Länge 2R/2 = R = 2


def test_basen_stufen_sind_dasselbe_gitter():
    B0 = S.dual_basis(98765, C.M31, 8)
    for stufe in LV.STUFEN:
        basis = LV.basis_stufe(B0, stufe)
        assert O.det_abs(basis) == C.M31 and all(S.kongruent(r, 98765, C.M31) for r in basis), stufe
    with pytest.raises(ValueError):
        LV.basis_stufe(B0, "gibt es nicht")
    assert L.lll(B0, (99, 100)).basis == LV.basis_stufe(B0, "lll99")
