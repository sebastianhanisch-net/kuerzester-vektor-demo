"""Gaußsche Heuristik für die Knotenzahl der Aufzählung (Formel, keine Messung). Nur Standardbibliothek.

Zur Ebene k (die letzten k Gram-Schmidt-Richtungen) gehören Teilvektoren, die in einer k-dimensionalen Kugel vom Radius R liegen. Die Heuristik setzt ihre
Zahl gleich dem Volumen der Kugel durch das Kovolumen der Projektion (Produkt der letzten k Werte ‖b*ᵢ‖); halbiert, weil nur die obere Hälfte gezählt wird.
Das ist eine Erwartung für „durchschnittliche“ Gitter. In den Messreihen trifft sie, wenn λ₁ nahe am Gauß-Radius liegt, und versagt bei den Gegenfällen mit einem weit darunter liegenden λ₁ (Deutung: wegen des kurzen Vektors, nicht getrennt gemessen;
RANDU in t = 3: 0,00055 geschätzt gegen 4 gezählt; a = m − 1 in t = 8: 8,6·10⁻⁸ geschätzt gegen 92 gezählt; Messung `tools/ausgabe_gegenfaelle.txt`).
"""

import math


def geschaetzte_knoten(r, R2, halbe=True):
    """Σ über die Ebenen k = 1 … n von V_k · R^k / Π_{j > n−k−1} √r_j (halbiert, wenn `halbe`). r = Liste der ‖b*ᵢ‖², R2 = Radius²."""
    n = len(r)
    if R2 <= 0:
        return 0.0
    logsum = 0.0
    tot = 0.0
    for k in range(1, n + 1):
        logsum += 0.5 * math.log(r[n - k])
        lg = (k / 2) * math.log(math.pi) - math.lgamma(k / 2 + 1) + (k / 2) * math.log(R2) - logsum
        if halbe:
            lg -= math.log(2)
        tot += math.exp(lg) if lg < 700 else float("inf")
    return tot
