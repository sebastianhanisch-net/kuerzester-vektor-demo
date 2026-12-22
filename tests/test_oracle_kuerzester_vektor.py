"""Orakel-Tests (DEMO-PLAYBOOK §12): Aufzählung, Spektraltest-Gitter und kürzester Vektor gegen einen anderen Rechenweg.

Anderer Rechenweg: Vollaufzählung im Kasten (jeder Vektor der Länge² ≤ B hat Einträge vom Betrag ≤ ⌊√B⌋), Knotenzählung nach der Definition (Projektion mit Brüchen, Kasten
um die Projektion), Gram-Schmidt und LLL-Bedingungen in Brüchen (`tests/oracle_gitter.py`). Die Instanzen sind kleine Spektraltest-Gitter (t ≤ 4), Zufalls-Moduln und -Multiplikatoren
aus SplitMix64 (Zufalls-Seed ab 1)."""

import math
from fractions import Fraction as F

import pytest

import kvk_enum as E
import kvk_live as LV
import kvk_lll as L
import kvk_spektral as S
import oracle_gitter as O
from kvk_rng import SplitMix64

ZUFALL = SplitMix64(1)
FAELLE = []
for _ in range(60):
    m = 7 + ZUFALL.below(90)
    t = 2 + ZUFALL.below(3)
    a = 1 + ZUFALL.below(m - 1)
    FAELLE.append((a, m, t))


@pytest.mark.parametrize("a,m,t", FAELLE[:30])
def test_kuerzester_vektor_gegen_kastenaufzaehlung(a, m, t):
    """λ₁² aus der Demo (LLL + sinkende Aufzählung) gleich dem Minimum der Kastenaufzählung; der Vektor ist kongruent und seine Länge² stimmt.
    Die Kastenvoraussetzung m > 2B (B = ⌊√λ₁²⌋) gilt hier: λ₁² ≤ 1,16·m (Hermite, t ≥ 2) und m ≥ 7."""
    B = S.dual_basis(a, m, t)
    lam2, vec, _, abbr = S.kuerzester(B)
    assert not abbr
    assert S.kongruent(vec, a, m) and S.norm2(vec) == lam2
    best, _ = O.box_shortest(a, m, t, lam2)
    assert best == lam2


@pytest.mark.parametrize("a,m,t", FAELLE[30:])
def test_lambda_gleich_auf_drei_basen(a, m, t):
    """λ₁² auf der Basis der Definition, der LLL(99/100)- und der BKZ-4-Basis gleich (jeweils sinkende Aufzählung, kein Limit)."""
    import kvk_bkz as K

    B = S.dual_basis(a, m, t)
    werte = []
    for basis in (B, L.lll(B, (99, 100)).basis, K.bkz(B, 4).basis):
        erg = E.aufzaehlen(basis, modus="loes")
        werte.append(int(erg.bester[1]) if erg.bester and erg.bester[1] < S.norm2(basis[0]) else S.norm2(basis[0]))
    assert werte[0] == werte[1] == werte[2]


@pytest.mark.parametrize("a,m,t", [f for f in FAELLE if f[2] <= 3][:8])
def test_knoten_je_ebene_gegen_zaehlung_nach_der_definition(a, m, t):
    """Knoten je Ebene der Demo-Aufzählung (FEST) gleich der Zählung nach der Definition, für die Basis der Definition und die LLL(99/100)-Basis."""
    B = S.dual_basis(a, m, t)
    lam2 = S.kuerzester(B)[0]
    for basis in (B, L.lll(B, (99, 100)).basis):
        erg = E.aufzaehlen(basis, R2=lam2, modus="fest")
        # Ebene k der Demo = Ebene k der Definition (0 = Blätter); die Zählung nach der Definition rechnet in Brüchen und mit einem Kasten um die Projektion
        assert tuple(O.tree_counts_by_definition(basis, F(lam2))) == erg.knoten_ebene


@pytest.mark.parametrize("a,m,t", FAELLE[:20])
def test_rekursion_in_brueche_gleich_demo_aufzaehlung(a, m, t):
    B = L.lll(S.dual_basis(a, m, t), (99, 100)).basis
    lam2 = S.kuerzester(B)[0]
    zaehl, sols = O.tree_counts(B, F(lam2))
    erg = E.aufzaehlen(B, R2=lam2, modus="fest")
    assert tuple(zaehl) == erg.knoten_ebene
    assert sorted(tuple(abs(x) for x in s) for s in sols) == sorted(tuple(abs(x) for x in E.gittervektor(B, k[0])) for k in erg.kandidaten)


def test_vollaufzaehlung_in_t_bis_4_findet_jeden_vektor_im_radius():
    """Alle Gitterpunkte der Länge² ≤ R² (obere Hälfte) aus der Demo gegen eine Kastenaufzählung desselben Radius."""
    for a, m, t in FAELLE[:12]:
        B = L.lll(S.dual_basis(a, m, t), (99, 100)).basis
        lam2 = S.kuerzester(B)[0]
        r2 = lam2 * 3
        if 4 * int(math.isqrt(r2)) >= 2 * m:      # Kasten braucht m > 2·⌊√R²⌋
            continue
        erg = E.aufzaehlen(B, R2=r2, modus="fest")
        demo = {tuple(abs(x) for x in E.gittervektor(B, k[0])) for k in erg.kandidaten}
        kasten = _alle_im_kasten(a, m, t, r2)
        assert demo == {tuple(abs(x) for x in v) for v in kasten}, (a, m, t)


def _alle_im_kasten(a, m, t, r2):
    import itertools

    b = math.isqrt(r2)
    assert m > 2 * b
    pa = [pow(a, i, m) for i in range(t)]
    gefunden = set()
    for rest in itertools.product(range(-b, b + 1), repeat=t - 1):
        s1 = O.centered(-sum(rest[i] * pa[i + 1] for i in range(t - 1)), m)
        v = (s1,) + rest
        if v != (0,) * t and abs(s1) <= b and O.norm2(v) <= r2:
            # nur die obere Hälfte: ein Vertreter je ±v
            if tuple(-x for x in v) not in gefunden:
                gefunden.add(v)
    return gefunden


def test_live_baum_gegen_zaehlung_nach_der_definition():
    """Die App-Funktion `baum` liefert für die gewählte Basis dieselben Knoten je Ebene wie die Zählung nach der Definition."""
    for gen, t in (("RANDU", 3), ("Mini-RANDU", 3), ("Mini-RANDU", 4)):
        a, m, _, _ = LV.generator_aus_wahl(gen, "")
        r = LV.baum(a, m, t, "LLL 99/100", "fest")
        B = L.lll(S.dual_basis(a, m, t), (99, 100)).basis
        assert tuple(r["gewaehlt"]["ebenen"]) == tuple(O.tree_counts_by_definition(B, F(r["lam2"])))
