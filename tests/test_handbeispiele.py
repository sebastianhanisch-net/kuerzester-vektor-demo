"""Handbeispiele des Plans (jede Zahl, die man von Hand nachrechnen kann) als Tests, mit dem unabhängigen Rechenweg aus `oracle_gitter.py`
(Brüche, Kastenaufzählung, Knotenzählung nach der Definition) und, wo es passt, gegen die Module der Demo."""

import math
from fractions import Fraction as F

import pytest

import kvk_bkz as K
import kvk_enum as E
import kvk_live as LV
import kvk_lll as L
import kvk_schaetzung as SCH
import kvk_spektral as S
import oracle_gitter as O

M31 = 2 ** 31
A_RANDU = 65539


# ----------------------------------------------------------------------------------------------------------------- 1. RANDU im Spektraltest
def test_randu_algebra_und_vektor():
    assert A_RANDU == 2 ** 16 + 3
    assert (A_RANDU - 3) ** 2 % M31 == 0                      # (a − 3)² = 2³² ist durch 2³¹ teilbar
    assert (A_RANDU ** 2 - 6 * A_RANDU + 9) % M31 == 0         # a² ≡ 6a − 9
    assert O.congruent((9, -6, 1), A_RANDU, M31) and S.kongruent((9, -6, 1), A_RANDU, M31)
    assert O.norm2((9, -6, 1)) == 118 == 81 + 36 + 1
    assert math.floor(math.sqrt(118)) == 10 and 11 ** 2 > 118  # Einträge vom Betrag höchstens 10


def test_randu_kasten_und_demo_finden_denselben_vektor():
    best, arg = O.box_shortest(A_RANDU, M31, 3, 118)
    assert best == 118 and arg == {(9, -6, 1), (-9, 6, -1)}
    z = S.spektral_zeile(A_RANDU, M31, 3)
    assert z["nu2"] == 118 and tuple(abs(x) for x in z["vektor"]) == (9, 6, 1)
    assert round(z["abstand"], 4) == 0.0921 == round(1 / math.sqrt(118), 4)


def test_randu_hermite_und_spektraltestwert():
    assert 118 ** 3 <= 2 * M31 ** 2                           # ν₃² ≤ γ₃ m^(2/3), kubiert
    s3 = S.s_wert(118, M31, 3)
    assert 5e-5 < s3 < 6e-5 and s3 == pytest.approx((118 ** 3 / (2 * M31 ** 2)) ** (1 / 3), rel=1e-12)


def test_randu_fuenfzehn_ebenen():
    ebenen = [k for k in range(-20, 21) if -6 < k < 10]
    assert len(ebenen) == 15
    x, ks = 1, set()
    folge = [x]
    for _ in range(20000):
        x = A_RANDU * x % M31
        folge.append(x)
    for i in range(len(folge) - 2):
        wert = 9 * folge[i] - 6 * folge[i + 1] + folge[i + 2]
        assert wert % M31 == 0
        ks.add(wert // M31)
    assert ks <= set(ebenen) and len(ks) == 15


def test_randu_zwei_und_vier_dimensionen():
    z2 = S.spektral_zeile(A_RANDU, M31, 2)
    assert z2["nu2"] == 2147221514 and tuple(sorted(map(abs, z2["vektor"]))) == (32765, 32767)
    assert 3 * z2["nu2"] ** 2 <= 4 * M31 ** 2 and z2["nu2"] / (2 / math.sqrt(3) * M31) > 0.86 and round(z2["S"], 3) == 0.866
    best4, arg4 = O.box_shortest(A_RANDU, M31, 4, 116)
    assert best4 == 116 and (9, 3, -5, 1) in arg4 and O.congruent((9, 3, -5, 1), A_RANDU, M31)
    z4 = S.spektral_zeile(A_RANDU, M31, 4)
    assert z4["nu2"] == 116 < S.spektral_zeile(A_RANDU, M31, 3)["nu2"]


# ----------------------------------------------------------------------------------------------------------------- 2. Mini-RANDU
def test_mini_randu():
    assert 131 == 2 ** 7 + 3 and (131 - 3) ** 2 % 2 ** 13 == 0
    best, arg = O.box_shortest(131, 2 ** 13, 3, 118)
    assert best == 118 and arg == {(9, -6, 1), (-9, 6, -1)}
    assert S.spektral_zeile(131, 2 ** 13, 3)["nu2"] == 118
    assert 118 ** 3 <= 2 * (2 ** 13) ** 2
    assert O.box_shortest(67, 2 ** 12, 3, 118)[0] == 118 and S.spektral_zeile(67, 2 ** 12, 3)["nu2"] == 118
    assert O.box_shortest(67, 2 ** 11, 3, 118)[0] == 114 and S.spektral_zeile(67, 2 ** 11, 3)["nu2"] == 114   # kleinste Zweierpotenz dieser Bauart: m = 2¹²


# ----------------------------------------------------------------------------------------------------------------- 3. Aufzählungsbaum RANDU, t = 3
@pytest.fixture(scope="module")
def randu_basen():
    B = O.dual_basis(A_RANDU, M31, 3)
    return B, O.lll(B, F(99, 100))


def test_randu_baum_gegeben_200_knoten(randu_basen):
    B, _ = randu_basen
    assert O.det_abs(B) == M31
    zaehl, sols = O.tree_counts(B, F(118))
    assert sum(zaehl) == 200 and zaehl == [2, 187, 11]
    assert len(sols) == 1 and O.norm2(sols[0]) == 118
    assert O.tree_counts_by_definition(B, F(118)) == zaehl      # zweiter Weg: Projektion und Kasten
    erg = E.aufzaehlen(B, R2=118, modus="fest")
    assert erg.knoten == 200 and erg.knoten_ebene == (2, 187, 11)


def test_randu_baum_nach_lll_4_knoten(randu_basen):
    B, red = randu_basen
    assert O.is_reduced(red, F(99, 100)) and O.det_abs(red) == M31 and all(O.congruent(r, A_RANDU, M31) for r in red)
    assert O.norm2(red[0]) == 118 and sorted(map(abs, red[0])) == [1, 6, 9]
    zaehl, _ = O.tree_counts(red, F(118))
    assert sum(zaehl) == 4 and zaehl == [2, 1, 1]
    assert O.tree_counts_by_definition(red, F(118)) == zaehl
    lll_demo = L.lll(B, (99, 100)).basis
    erg = E.aufzaehlen(lll_demo, R2=118, modus="fest")
    assert erg.knoten == 4 and erg.knoten_ebene == (2, 1, 1)
    assert 200 / 4 == 50


def test_randu_baum_ueber_die_live_funktion():
    g = LV.baum(A_RANDU, M31, 3, "Basis der Definition", "fest")
    r = LV.baum(A_RANDU, M31, 3, "LLL 99/100", "fest")
    assert (g["gewaehlt"]["knoten"], r["gewaehlt"]["knoten"], r["gegeben"]["knoten"], r["lam2"]) == (200, 4, 200, 118)


def test_gausssche_heuristik_randu():
    _, red = (None, O.lll(O.dual_basis(A_RANDU, M31, 3), F(99, 100)))
    schaetz = O.est_nodes(red, F(118))
    assert schaetz < 0.001 and 4 / schaetz > 5000
    r = K.gso_ganz(red)[1]
    assert SCH.geschaetzte_knoten(r, 118) == pytest.approx(schaetz, rel=1e-9)
    assert round(schaetz, 5) == 0.00055


# ----------------------------------------------------------------------------------------------------------------- 4. kleines Gitter t = 4, m = 31, a = 7
M4, A4 = 31, 7
B_HAND = [[-1, 2, 1, 0], [-2, 0, 0, 1], [0, 1, -2, -1], [0, 2, -1, 2]]


def test_t4_kuerzester_vektor_und_potenzen():
    assert [pow(A4, i, M4) for i in range(4)] == [1, 7, 18, 2]
    best, arg = O.box_shortest(A4, M4, 4, 5)
    assert best == 5 and arg == {(-2, 0, 0, 1), (2, 0, 0, -1)}
    b4, _ = O.box_shortest(A4, M4, 4, 4)
    assert b4 is None or b4 > 4


def test_t4_handbasis_ist_reduziert_aber_nicht_kuerzest():
    assert all(O.congruent(r, A4, M4) for r in B_HAND) and O.det_abs(B_HAND) == M4
    assert O.is_reduced(B_HAND, F(3, 4))
    assert O.norm2(B_HAND[0]) == 6 > 5 == O.norm2(B_HAND[1])


def test_t4_knoten_gegeben_und_reduziert():
    B4 = O.dual_basis(A4, M4, 4)
    zg, sg = O.tree_counts(B4, F(5))
    zh, sh = O.tree_counts(B_HAND, F(5))
    assert zg == [2, 29, 11, 3] and sum(zg) == 45 and zh == [2, 2, 1, 1] and sum(zh) == 6
    assert O.tree_counts_by_definition(B4, F(5)) == zg and O.tree_counts_by_definition(B_HAND, F(5)) == zh
    assert len(sg) == 1 and len(sh) == 1
    assert E.aufzaehlen(B4, R2=5, modus="fest").knoten_ebene == (2, 29, 11, 3)
    assert E.aufzaehlen(B_HAND, R2=5, modus="fest").knoten_ebene == (2, 2, 1, 1)


def test_t4_lll_99_findet_den_kuerzesten_lll_34_nicht():
    B4 = O.dual_basis(A4, M4, 4)
    l99, l75 = O.lll(B4, F(99, 100)), O.lll(B4, F(3, 4))
    assert O.is_reduced(l99, F(99, 100)) and O.is_reduced(l75, F(3, 4)) and O.det_abs(l99) == M4
    assert O.norm2(l99[0]) == 5 and sum(O.tree_counts(l99, F(5))[0]) == 5
    assert O.norm2(l75[0]) == 6                                  # Lehrbuch-LLL(3/4) liefert hier b₁ mit Länge² 6
    assert S.norm2(L.lll(B4, (99, 100)).basis[0]) == 5 and S.norm2(L.lll(B4, (3, 4)).basis[0]) == 6   # die Demo-LLL dasselbe


def test_t4_gaussche_heuristik_35_5_gegen_45():
    B4 = O.dual_basis(A4, M4, 4)
    assert round(O.est_nodes(B4, F(5)), 1) == 35.5
    assert SCH.geschaetzte_knoten(K.gso_ganz(B4)[1], 5) == pytest.approx(O.est_nodes(B4, F(5)), rel=1e-9)


# ----------------------------------------------------------------------------------------------------------------- 5. BKZ-Schritt mit β = 4
def test_bkz_schritt_einfuegen():
    v = (-2, 0, 0, 1)
    koeff = [0, 1, 0, 0]                        # v = b₂ der Handbasis (aus den Zeilen ablesbar)
    assert tuple(sum(k * B_HAND[i][c] for i, k in enumerate(koeff)) for c in range(4)) == v
    assert math.gcd(*koeff) == 1
    U, j0 = K.euklid_ergaenzung(koeff)
    assert j0 == 1 and U == [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    ins = [list(B_HAND[1]), list(B_HAND[0]), list(B_HAND[2]), list(B_HAND[3])]
    assert O.det_abs(ins) == M4                                  # vorn eingefügt bleibt die Determinante 31
    nach = O.lll(ins, F(3, 4))
    assert O.is_reduced(nach, F(3, 4)) and O.norm2(nach[0]) == 5
    res = K.bkz(B_HAND, 4, lll_delta=(3, 4))
    assert S.norm2(res.basis[0]) == 5 and O.det_abs(res.basis) == M4 and res.einfuegungen >= 1


def test_euklid_ergaenzung_3_5_bleibt_unimodular():
    U, j0 = K.euklid_ergaenzung([3, 5])
    assert abs(U[0][0] * U[1][1] - U[0][1] * U[1][0]) == 1
    xs = [3, 5]
    zeilen = [[1, 0], [0, 1]]
    while sum(1 for c in xs if c) > 1:
        a0 = min((i for i in range(2) if xs[i]), key=lambda i: abs(xs[i]))
        a1 = 1 - a0
        q = xs[a1] // xs[a0]
        xs[a1] -= q * xs[a0]
        zeilen[a0] = [zeilen[a0][c] + q * zeilen[a1][c] for c in range(2)]
    assert sorted(xs) == [0, 1] and abs(zeilen[0][0] * zeilen[1][1] - zeilen[0][1] * zeilen[1][0]) == 1


# ----------------------------------------------------------------------------------------------------------------- 6. NR-LCG und MINSTD
def test_nr_lcg_t3():
    best, arg = O.box_shortest_3d(1664525, 2 ** 32, 2322494)
    assert best == 2322494 and arg == {(133, 1073, -1074), (-133, -1073, 1074)}
    assert 2322494 ** 3 <= 2 * (2 ** 32) ** 2 and round((2322494 ** 3 / (2 * 2 ** 64)) ** (1 / 3), 3) == 0.698
    z = S.spektral_zeile(1664525, 2 ** 32, 3)
    assert z["nu2"] == 2322494 and round(z["S"], 3) == 0.698


def test_minstd_t3():
    m = 2 ** 31 - 1
    best, arg = O.box_shortest_3d(16807, m, 408197)
    assert best == 408197 and arg == {(90, -44, 631), (-90, 44, -631)}
    z = S.spektral_zeile(16807, m, 3)
    assert z["nu2"] == 408197 and round(z["S"], 3) == 0.195


# ----------------------------------------------------------------------------------------------------------------- 7. Rechenproben der Plantexte
def test_rechenproben():
    assert 2 ** 31 - 1 == 2147483647
    assert 5.6 <= 200001 / 35174 < 5.7                         # 5,686: mindestens 5,6-fach, nicht 5,7
    assert 200001 // 5 == 40000 and 200001 // 11 == 18181 and 200001 // 161 == 1242 and 200001 // 4532 == 44
    assert round(6605 / 5749, 2) == 1.15 and round(39525 / 12560, 1) == 3.1 and round(35174 / 15305, 1) == 2.3
    assert round(501982 / 197900, 1) == 2.5 and round(501982 / 167400, 1) == 3.0
