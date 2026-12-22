"""Spektraltest-Gitter (duales Gitter eines Kongruenzgenerators) und die Wahrheit λ₁² aus der Aufzählung. Nur Standardbibliothek.

Der Generator x → a·x mod m erzeugt Folgenglieder, deren t-Tupel auf Ebenen liegen. Das **duale Gitter** L*ₜ(a, m) ist die Menge aller s ∈ Zᵗ mit
s₁ + s₂·a + … + sₜ·aᵗ⁻¹ ≡ 0 (mod m). Seine Basis der Definition ist (m, 0, …, 0) und (−aⁱ mod m, …, 1 an Stelle i+1, …), die Determinante ist m.
Der kürzeste Vektor hat die Länge νₜ; die Ebenen des Generators haben den Abstand 1/νₜ (ob ein tatsächlicher Lauf das ganze Gitter belegt, ist hier
nicht Gegenstand). Der Spektraltest-Wert Sₜ = νₜ² / (γₜ · m^(2/t)) vergleicht νₜ² mit der Hermite-Schranke; γₜ ist bis t = 8 exakt bekannt.
"""

import math
from fractions import Fraction

import kvk_enum as E
import kvk_lll as L

# Hermite-Konstanten γ_t^t (Quadratnorm-Konvention): γ_2² = 4/3, γ_3³ = 2, γ_4⁴ = 4, γ_5⁵ = 8, γ_6⁶ = 64/3, γ_7⁷ = 64, γ_8⁸ = 256.
HERMITE_HOCH = {1: Fraction(1), 2: Fraction(4, 3), 3: Fraction(2), 4: Fraction(4), 5: Fraction(8), 6: Fraction(64, 3), 7: Fraction(64), 8: Fraction(256)}

GENERATOREN = {
    "RANDU": (65539, 1 << 31),
    "Mini-RANDU": (131, 1 << 13),
    "NR-LCG": (1664525, 1 << 32),
    "MINSTD": (16807, (1 << 31) - 1),
}
M31 = (1 << 31) - 1


def dual_basis(a, m, t):
    """Basis der Definition des dualen Gitters: Zeilen (m, 0, …, 0) und (−aⁱ mod m, 0, …, 1 an Stelle i, …, 0), Determinante m."""
    if t < 1:
        raise ValueError("t muss mindestens 1 sein")
    if m < 2:
        raise ValueError("m muss mindestens 2 sein")
    B = [[m] + [0] * (t - 1)]
    for i in range(1, t):
        zeile = [(-pow(a, i, m)) % m] + [0] * (t - 1)
        zeile[i] = 1
        B.append(zeile)
    return B


def kongruent(s, a, m):
    """Liegt s im dualen Gitter, also s₁ + s₂·a + … ≡ 0 (mod m)?"""
    return sum(int(s[i]) * pow(a, i, m) for i in range(len(s))) % m == 0


def norm2(v):
    return sum(int(x) * int(x) for x in v)


def hermite_gamma(t):
    """γ_t (Quadratnorm-Konvention) für t ≤ 8, sonst None."""
    h = HERMITE_HOCH.get(t)
    return None if h is None else float(h) ** (1.0 / t)


def s_wert(nu2, m, t):
    """Sₜ = νₜ² / (γₜ · m^(2/t)); None für t > 8 (γₜ dort nicht in der Demo). Höchstens 1 laut Hermite-Schranke."""
    g = hermite_gamma(t)
    if g is None:
        return None
    return float(nu2) / (g * float(m) ** (2.0 / t))


def kuerzester(B, limit=None):
    """Kürzester Vektor der Gitterbasis B: LLL(99/100), danach sinkende Aufzählung (Startradius |b₁|²).
    Rückgabe (λ₁², Vektor, Knoten, abgebrochen); bei Abbruch ist λ₁² nur eine obere Schranke (|b₁|² beziehungsweise bester bisher)."""
    red = L.lll(B, (99, 100)).basis
    erg = E.aufzaehlen(red, modus="loes", limit=limit)
    b1 = norm2(red[0])
    best = erg.bester
    if best is None or best[1] >= b1:
        return b1, tuple(red[0]), erg.knoten, erg.abgebrochen
    return int(best[1]), E.gittervektor(red, best[0]), erg.knoten, erg.abgebrochen


def spektral_zeile(a, m, t, limit=None):
    """Eine Zeile des Spektraltests: ν_t², Vektor, Ebenenabstand 1/ν_t, S_t (t ≤ 8), Kongruenzprobe des Vektors."""
    B = dual_basis(a, m, t)
    lam2, vec, knoten, abbr = kuerzester(B, limit)
    return {
        "t": t, "nu2": lam2, "vektor": vec, "abstand": 1.0 / math.sqrt(lam2), "S": s_wert(lam2, m, t),
        "kongruent": kongruent(vec, a, m), "knoten": knoten, "abgebrochen": abbr,
    }
