"""Spektraltest-Gitter (`kvk_spektral`): Basis der Definition, Kongruenz, Determinante, Hermite-Schranke, Monotonie in t, Basisunabhängigkeit von ν_t²."""

from fractions import Fraction as F

import pytest

import kvk_bkz as K
import kvk_lll as L
import kvk_spektral as S
import oracle_gitter as O
from kvk_rng import SplitMix64

ZUFALL = SplitMix64(7)
GITTER = [(1 + ZUFALL.below(m - 1), m, 2 + ZUFALL.below(4)) for m in (97, 101, 211, 509, 1021, 2039, 4093, 8191)]


def test_basis_der_definition_hat_die_form_des_plans():
    B = S.dual_basis(7, 31, 4)
    assert B == [[31, 0, 0, 0], [24, 1, 0, 0], [13, 0, 1, 0], [29, 0, 0, 1]]     # −7 mod 31 = 24, −49 mod 31 = 13, −343 mod 31 = 29
    assert O.det_abs(B) == 31


@pytest.mark.parametrize("a,m,t", GITTER)
def test_jede_zeile_ist_kongruent_und_die_determinante_ist_m(a, m, t):
    B = S.dual_basis(a, m, t)
    assert all(S.kongruent(r, a, m) for r in B) and O.det_abs(B) == m


def test_dimension_1_und_ungueltige_eingaben():
    assert S.dual_basis(5, 13, 1) == [[13]]
    z = S.spektral_zeile(5, 13, 1)
    assert z["nu2"] == 169 and z["vektor"] in ((13,), (-13,))
    with pytest.raises(ValueError):
        S.dual_basis(5, 13, 0)
    with pytest.raises(ValueError):
        S.dual_basis(5, 1, 3)


@pytest.mark.parametrize("a,m,t", GITTER)
def test_nu2_wird_mit_der_dimension_nicht_laenger(a, m, t):
    """Das duale Gitter in t Dimensionen steckt (mit angehängter Null) im Gitter in t + 1 Dimensionen: ν_{t+1}² ≤ ν_t²."""
    assert S.spektral_zeile(a, m, t + 1)["nu2"] <= S.spektral_zeile(a, m, t)["nu2"]


@pytest.mark.parametrize("a,m,t", GITTER)
def test_s_wert_liegt_hoechstens_bei_1(a, m, t):
    z = S.spektral_zeile(a, m, t)
    assert 0 < z["S"] <= 1.0 + 1e-12      # Hermite-Schranke: ν_t² ≤ γ_t · m^(2/t)


def test_s_wert_nur_bis_t_8():
    assert S.hermite_gamma(9) is None and S.s_wert(10, 100, 9) is None
    assert [S.HERMITE_HOCH[t] for t in range(1, 9)] == [F(1), F(4, 3), F(2), F(4), F(8), F(64, 3), F(64), F(256)]
    assert S.hermite_gamma(2) == pytest.approx((4 / 3) ** 0.5, rel=1e-12)


@pytest.mark.parametrize("a,m,t", GITTER)
def test_nu2_haengt_nicht_an_der_basis(a, m, t):
    """λ₁² auf der Basis der Definition, der LLL-Basis und der BKZ-4-Basis (sinkende Aufzählung) ist gleich."""
    import kvk_enum as E

    B = S.dual_basis(a, m, t)
    ref = S.spektral_zeile(a, m, t)["nu2"]
    for basis in (B, L.lll(B, (3, 4)).basis, K.bkz(B, 4).basis):
        erg = E.aufzaehlen(basis, modus="loes")
        b1 = S.norm2(basis[0])
        wert = int(erg.bester[1]) if erg.bester and erg.bester[1] < b1 else b1
        assert wert == ref


def test_a_gleich_1_und_a_gleich_m_minus_1():
    """a = 1: (−1, 1, 0, …) ist im Gitter, also ν² = 2. a = m − 1: a² ≡ 1, also ist (1, 0, 1, 0, …) im Gitter (ν² = 2 für t ≥ 3)."""
    assert S.spektral_zeile(1, 1009, 4)["nu2"] == 2
    assert S.spektral_zeile(1008, 1009, 5)["nu2"] == 2
    assert S.spektral_zeile(1008, 1009, 2)["nu2"] == 2     # t = 2: (1, 1) ist im Gitter (1 + a ≡ 0)


def test_m_gerade_und_prim():
    assert S.spektral_zeile(5, 64, 3)["kongruent"] and S.spektral_zeile(5, 97, 3)["kongruent"]


def test_kuerzester_bei_abbruch_ist_eine_obere_schranke():
    B = S.dual_basis(65539, 2 ** 31, 4)
    lam2, vec, kn, abbr = S.kuerzester(B, limit=1)
    assert abbr and S.kongruent(vec, 65539, 2 ** 31) and S.norm2(vec) == lam2 >= 116
