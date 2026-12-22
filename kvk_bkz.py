"""BKZ (Schnorr/Euchner) in eigener Niederschrift: Block-SVP durch Aufzählung im projizierten Block, Einfügen des kürzesten Blockvektors, LLL danach.
Nur Standardbibliothek. Ohne Pruning, ohne Vergleich mit fplll; Lesestufe der Quelle K/S (QUELLEN.md), der Code ist nicht gegen die Literatur geprüft.

Zähleinheiten (nie vermischen): **Blockknoten** (Teilvektoren der Block-Aufzählungen, Dimension ≤ β) und LLL-Vertauschungen; die **Aufzählknoten** der
anschließenden Suche nach dem kürzesten Vektor zählt `kvk_enum`. β = 2 heißt reines LLL (keine Blockaufzählung).

Schnittstelle:
    bkz(B, beta, delta_bkz=(99, 100), lll_delta=(99, 100), max_runden=40, knoten_limit=2_000_000) -> BKZErgebnis(basis, blockknoten, vertauschungen, runden, einfuegungen, aufrufe, abbrueche)
    euklid_ergaenzung(x) -> (U, j0): unimodulare Matrix U (Zeilen), x·U-Version siehe Docstring
"""

import math
from fractions import Fraction
from typing import NamedTuple

import kvk_lll as L


class BKZErgebnis(NamedTuple):
    basis: list
    blockknoten: int     # Summe der Knoten aller Block-Aufzählungen (Zähleinheit Blockknoten)
    vertauschungen: int  # LLL-Vertauschungen (andere Einheit, nie in Knoten umgerechnet)
    runden: int
    einfuegungen: int    # wie oft ein kürzerer Blockvektor eingefügt wurde
    aufrufe: int         # Zahl der Block-Aufzählungen
    abbrueche: int       # Block-Aufzählungen, die am Knotenlimit endeten


def gso_ganz(B):
    """Ganzzahliges Gram-Schmidt (Cohen): Rückgabe (mu, r) als Gleitkommazahlen, mu[i][j] für j < i, r[i] = ‖b*_i‖²; B muss linear unabhängig sein."""
    b = [[int(v) for v in row] for row in B]
    n = len(b)
    G = [[sum(x * y for x, y in zip(b[i], b[j])) for j in range(n)] for i in range(n)]
    d = [1] + [0] * n
    lam = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, i + 1):
            u = G[i - 1][j - 1]
            for l in range(1, j):
                u = (d[l] * u - lam[i][l] * lam[j][l]) // d[l - 1]
            if j < i:
                lam[i][j] = u
            else:
                if u <= 0:
                    raise ValueError("Zeilen linear abhängig")
                d[i] = u
    mu = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i):
            mu[i][j] = lam[i + 1][j + 1] / d[j + 1]
    r = [d[i + 1] / d[i] for i in range(n)]
    return mu, r


def euklid_ergaenzung(x):
    """Aus teilerfremden Koeffizienten x (nicht alle null) eine unimodulare Zeilenoperation, die x auf eine Einheitszeile bringt.
    Rückgabe (U, j0): U ist die ganzzahlige Matrix mit |det U| = 1, die als Zeilenoperation auf die Blockzeilen v angewendet wird (v' = U·v); in v'
    steht der Vektor Σ xᵢ·vᵢ als Zeile j0 (bis auf das Vorzeichen, das am Ende korrigiert wird). Misslingt das (ggT ≠ 1), ist U None."""
    n = len(x)
    xs = [int(c) for c in x]
    U = [[int(i == j) for j in range(n)] for i in range(n)]
    while sum(1 for c in xs if c) > 1:
        j0 = min((i for i in range(n) if xs[i]), key=lambda i: abs(xs[i]))
        for j in range(n):
            if j != j0 and xs[j]:
                q = xs[j] // xs[j0]
                if q:
                    xs[j] -= q * xs[j0]
                    U[j0] = [a + q * b for a, b in zip(U[j0], U[j])]
    j0 = next(i for i in range(n) if xs[i])
    if abs(xs[j0]) != 1:
        return None, j0
    if xs[j0] == -1:
        U[j0] = [-a for a in U[j0]]
    return U, j0


def block_svp(mu, r, k, kk, R2, limit):
    """Kürzester Nichtnullvektor der Projektion π_k(b_k … b_{kk−1}) mit Länge² < R2 (strikt kürzer als der Startradius), wenn es ihn gibt.
    Rückgabe (p, x, knoten, abgebrochen): p = Länge² (Gleitkomma), x = Koeffizienten bezüglich b_k … b_{kk−1} (obere Hälfte), oder p None."""
    n = kk - k
    ml = [[mu[k + i][k + j] if j < i else 0.0 for j in range(n)] for i in range(n)]
    rl = r[k:kk]
    x = [0] * n
    st = {"knoten": 0, "abbruch": False, "R2": R2, "p": None, "x": None}

    def rec(l, part, nz):
        # Ebene l: Wert x_l aus der Mitte c = −Σ_{j>l} x_j·μ_{j,l} im Zickzack (Schnorr/Euchner); ohne nichtverschwindenden Kopf nur x ≥ 0
        c = 0.0
        for j in range(l + 1, n):
            if x[j]:
                c -= x[j] * ml[j][l]
        if not nz:
            xv = 0
            while True:
                p = xv * xv * rl[l]          # kein Teilvektor oberhalb: der Teilabstand ist nur dieser Term
                if not p < st["R2"]:
                    break
                x[l] = xv
                st["knoten"] += 1
                if st["knoten"] > limit:
                    st["abbruch"] = True
                    break
                if l == 0:
                    if xv > 0:
                        st["R2"], st["p"], st["x"] = p, p, list(x)
                else:
                    rec(l - 1, p, xv != 0)
                    if st["abbruch"]:
                        break
                xv += 1
            x[l] = 0
            return
        a = math.floor(c)
        bb = a + 1
        while True:
            da, db = c - a, bb - c
            if da <= db:
                xv, a, dd = a, a - 1, da
            else:
                xv, bb, dd = bb, bb + 1, db
            p = part + dd * dd * rl[l]
            if not p < st["R2"]:
                break
            x[l] = xv
            st["knoten"] += 1
            if st["knoten"] > limit:
                st["abbruch"] = True
                break
            if l == 0:
                if p < st["R2"]:
                    st["R2"], st["p"], st["x"] = p, p, list(x)
            else:
                rec(l - 1, p, True)
                if st["abbruch"]:
                    break
        x[l] = 0

    rec(n - 1, 0.0, False)
    return st["p"], st["x"], st["knoten"], st["abbruch"]


def bkz(B, beta, delta_bkz=(99, 100), lll_delta=(99, 100), max_runden=40, knoten_limit=2_000_000):
    """BKZ mit Blockgröße β. β ≤ 2 liefert die LLL-Basis. Die Rückgabebasis erzeugt dasselbe Gitter (unimodulare Umformungen)."""
    dbk = float(Fraction(*delta_bkz)) if isinstance(delta_bkz, tuple) else float(delta_bkz)
    red = L.lll(B, lll_delta)
    basis = red.basis
    vert = red.vertauschungen
    n = len(basis)
    blockknoten = runden = einf = aufrufe = abbr = 0
    if beta <= 2 or n < 3:
        return BKZErgebnis(basis, 0, vert, 0, 0, 0, 0)
    for _ in range(max_runden):
        runden += 1
        geaendert = False
        for k in range(n - 1):
            kk = min(k + beta, n)
            mu, r = gso_ganz(basis)
            p, x, kn, ab = block_svp(mu, r, k, kk, dbk * r[k], knoten_limit)
            blockknoten += kn
            aufrufe += 1
            abbr += 1 if ab else 0
            if p is None:
                continue
            U, j0 = euklid_ergaenzung(x)
            if U is None:
                continue
            block = [basis[k + i] for i in range(kk - k)]
            neu = [[sum(U[i][j] * block[j][c] for j in range(len(block))) for c in range(len(block[0]))] for i in range(len(block))]
            kopf = neu[j0]
            neu_block = [kopf] + [neu[i] for i in range(len(neu)) if i != j0]
            ergebnis = L.lll(basis[:k] + neu_block + basis[kk:], lll_delta)
            basis = ergebnis.basis
            vert += ergebnis.vertauschungen
            einf += 1
            geaendert = True
        if not geaendert:
            break
    return BKZErgebnis(basis, blockknoten, vert, runden, einf, aufrufe, abbr)
