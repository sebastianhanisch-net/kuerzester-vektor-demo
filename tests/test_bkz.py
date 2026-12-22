"""BKZ (`kvk_bkz`): Block-SVP gegen Vollaufzählung im Block, Einfügen unimodular, Ergebnis reduziert und dasselbe Gitter, β ≤ 2 gleich LLL, Zähler."""

import itertools
from fractions import Fraction as F

import pytest

import kvk_bkz as K
import kvk_lll as L
import kvk_spektral as S
import oracle_gitter as O
from kvk_rng import SplitMix64

ZUFALL = SplitMix64(11)


def _block_minimum(B, k, kk, R2):
    """Vollaufzählung: kleinste projizierte Länge² eines Nichtnullvektors im Block [k, kk) (Koeffizienten −4 … 4), Brüche."""
    mu, r, _ = O.gso(B)
    n = kk - k
    best = None
    for x in itertools.product(range(-4, 5), repeat=n):
        if not any(x):
            continue
        p = sum(r[k + i] * (x[i] + sum(mu[k + j][k + i] * x[j] for j in range(i + 1, n))) ** 2 for i in range(n))
        if p < R2 and (best is None or p < best):
            best = p
    return best


@pytest.mark.parametrize("nr", range(6))
def test_block_svp_gegen_vollaufzaehlung(nr):
    m = 101 + 2 * nr
    a = 2 + ZUFALL.below(m - 3)
    B = L.lll(S.dual_basis(a, m, 5), (99, 100)).basis
    mu, r = K.gso_ganz(B)
    R2 = 0.99 * r[0]
    p, x, kn, ab = K.block_svp(mu, r, 0, 4, R2, 1_000_000)
    ref = _block_minimum(B, 0, 4, F(99, 100) * O.gso(B)[1][0])
    assert not ab and kn > 0
    if ref is None:
        assert p is None
    else:
        assert p == pytest.approx(float(ref), rel=1e-9)


def test_gso_ganz_gegen_brueche():
    B = L.lll(S.dual_basis(1234, 8191, 5), (99, 100)).basis
    mu, r = K.gso_ganz(B)
    muf, rf, _ = O.gso(B)
    assert r == pytest.approx([float(v) for v in rf], rel=1e-12)
    assert all(mu[i][j] == pytest.approx(float(muf[i][j]), rel=1e-12, abs=1e-15) for i in range(5) for j in range(i))
    with pytest.raises(ValueError):
        K.gso_ganz([[1, 2], [2, 4]])


@pytest.mark.parametrize("x", [[0, 1, 0, 0], [3, 5], [1, 1], [-1], [6, 10, 15], [-2, 3, 0, 7], [4, 6]])
def test_euklid_ergaenzung_ist_unimodular_und_erzeugt_den_vektor(x):
    import math

    ergebnis, j0 = K.euklid_ergaenzung(x)
    if math.gcd(*[abs(c) for c in x if c]) != 1:
        assert ergebnis is None
        return
    n = len(x)
    # |det U| = 1
    assert abs(O.det_abs(ergebnis)) == 1
    # Zeile j0 von U·v (v = Einheitsvektoren) ist genau x (bis auf das Vorzeichen, das der Code richtet): Zeile j0 = x
    assert ergebnis[j0] == list(x) or ergebnis[j0] == [-c for c in x]
    assert n == len(ergebnis)


def test_euklid_ergaenzung_nicht_teilerfremd():
    assert K.euklid_ergaenzung([2, 4])[0] is None


@pytest.mark.parametrize("beta", [4, 6, 10])
def test_bkz_ergebnis_ist_dasselbe_gitter_und_reduziert(beta):
    a, m, t = 123456789, 2 ** 31 - 1, 12
    B = S.dual_basis(a, m, t)
    res = K.bkz(B, beta)
    assert O.det_abs(res.basis) == m                         # gleiche Determinante, ganzzahlige Zeilen: dasselbe Gitter
    assert all(S.kongruent(r, a, m) for r in res.basis)      # jede Zeile liegt im Gitter
    assert O.is_reduced(res.basis, F(99, 100))
    assert S.norm2(res.basis[0]) <= S.norm2(L.lll(B, (99, 100)).basis[0])
    assert res.blockknoten > 0 and res.aufrufe >= 1 and res.runden >= 1 and res.vertauschungen >= 0


def test_beta_kleiner_gleich_2_ist_reines_lll():
    B = S.dual_basis(98765, 2 ** 31 - 1, 8)
    ref = L.lll(B, (99, 100))
    for beta in (1, 2):
        res = K.bkz(B, beta)
        assert res.basis == ref.basis and res.blockknoten == 0 and res.vertauschungen == ref.vertauschungen and res.einfuegungen == 0


def test_bkz_findet_in_kleinen_gittern_den_kuerzesten_vektor_haeufiger_als_lll():
    """Nicht „immer“: nur die Ordnung auf 12 festen Instanzen (t = 12): BKZ-8 liefert nie einen längeren ersten Vektor als LLL(99/100) und in mindestens einer Instanz einen kürzeren."""
    kuerzer = 0
    for a in [1 + ZUFALL.below(2 ** 31 - 2) for _ in range(12)]:
        B = S.dual_basis(a, 2 ** 31 - 1, 12)
        n_lll = S.norm2(L.lll(B, (99, 100)).basis[0])
        n_bkz = S.norm2(K.bkz(B, 8).basis[0])
        assert n_bkz <= n_lll
        kuerzer += int(n_bkz < n_lll)
    assert kuerzer >= 1


def test_blocklimit_bricht_ab_und_zaehlt():
    B = S.dual_basis(98765, 2 ** 31 - 1, 16)
    res = K.bkz(B, 16, knoten_limit=50)
    assert res.abbrueche >= 1 and res.blockknoten >= 50
