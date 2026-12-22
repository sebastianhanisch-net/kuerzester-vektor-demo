"""Unabhängiger Rechenweg für die Orakel- und Handbeispiel-Tests (Stück 3): eigener Code mit Brüchen (`fractions`) und Vollaufzählung im Kasten,
ohne Import aus der Demo. Stammt aus dem Handbeispiel-Skript des Plans (`handbeispiele_03.py`), mit einer zusätzlichen schnellen Fassung der Kastenaufzählung (numpy).

Zweiter Weg je Zahl: Kasten-Aufzählung (jeder Vektor der Norm höchstens B steht im Kasten |s_i| ≤ ⌊√B⌋), Kongruenzprobe der gefundenen Vektoren,
Knotenzählung nach der Definition (Teilvektoren mit exakt berechneter Projektion) statt über die Rekursion, LLL-Bedingungen nach Definition in Brüchen."""
import itertools
import math
from fractions import Fraction as F

import numpy as np

# ------------------------------------------------------------------------------------------------ Grundbausteine
def dual_basis(a, m, t):
    """Zeilen (m,0,..,0) und (-a^(i-1) mod m, ..., 1 an Stelle i, ...): Gitter aller s mit s1 + s2*a + ... + st*a^(t-1) = 0 (mod m), Determinante m."""
    B = [[m] + [0] * (t - 1)]
    for i in range(1, t):
        row = [(-pow(a, i, m)) % m] + [0] * (t - 1)
        row[i] = 1
        B.append(row)
    return B


def congruent(s, a, m):
    return sum(s[i] * pow(a, i, m) for i in range(len(s))) % m == 0


def centered(x, m):
    x %= m
    return x - m if x > m // 2 else x


def norm2(v):
    return sum(x * x for x in v)


def box_shortest(a, m, t, bound2):
    """Alle s mit s_2..s_t in [-B, B] (B = floor(sqrt(bound2))), s_1 als betragskleinster Rest. Jeder Vektor mit Norm^2 <= bound2 liegt in diesem Kasten
    (Voraussetzung m > 2B, damit der Rest eindeutig ist). Rückgabe: (kleinste Norm^2 über alle s != 0 mit |s_1| <= B, Menge der Minimierer)."""
    B = math.isqrt(bound2)
    assert m > 2 * B
    pa = [pow(a, i, m) for i in range(t)]
    best, arg = None, set()
    for rest in itertools.product(range(-B, B + 1), repeat=t - 1):
        s1 = centered(-sum(rest[i] * pa[i + 1] for i in range(t - 1)), m)
        if abs(s1) > B:
            continue
        v = (s1,) + rest
        n2 = norm2(v)
        if n2 == 0:
            continue
        if best is None or n2 < best:
            best, arg = n2, {v}
        elif n2 == best:
            arg.add(v)
    return best, arg


def box_shortest_3d(a, m, bound2):
    """Wie box_shortest für t = 3, mit numpy über die mittlere Koordinate vektorisiert (schnell auch für Kästen mit Kantenlänge einigen Tausend)."""
    B = math.isqrt(bound2)
    assert m > 2 * B
    p1, p2 = a % m, (a * a) % m
    s2 = np.arange(-B, B + 1, dtype=np.int64)
    best, arg = None, set()
    for s3 in range(-B, B + 1):
        s1 = (-(s3 * p2 + s2 * p1)) % m
        s1 = np.where(s1 > m // 2, s1 - m, s1)
        ok = np.abs(s1) <= B
        n2 = s1 * s1 + s2 * s2 + s3 * s3
        n2 = np.where(ok & (n2 > 0), n2, np.iinfo(np.int64).max)
        lo = int(n2.min())
        if lo == np.iinfo(np.int64).max:
            continue
        if best is None or lo < best:
            best, arg = lo, set()
        if lo == best:
            for i in np.nonzero(n2 == lo)[0]:
                arg.add((int(s1[i]), int(s2[i]), s3))
    return best, arg


def gso(B):
    """Exaktes Gram-Schmidt in Brüchen: mu, r = |b_i*|^2, bs = b_i*."""
    n = len(B)
    mu = [[F(0)] * n for _ in range(n)]
    r, bs = [], []
    for i in range(n):
        v = [F(x) for x in B[i]]
        for j in range(i):
            mu[i][j] = sum(F(B[i][c]) * bs[j][c] for c in range(len(v))) / r[j]
            v = [v[c] - mu[i][j] * bs[j][c] for c in range(len(v))]
        bs.append(v)
        r.append(sum(x * x for x in v))
    return mu, r, bs


def is_reduced(B, delta):
    """LLL-reduziert nach Definition: |mu_ij| <= 1/2 und Lovász-Bedingung r_k >= (delta - mu_k,k-1^2) * r_(k-1)."""
    mu, r, _ = gso(B)
    n = len(B)
    size_ok = all(abs(mu[i][j]) <= F(1, 2) for i in range(n) for j in range(i))
    lov_ok = all(r[k] >= (delta - mu[k][k - 1] ** 2) * r[k - 1] for k in range(1, n))
    return size_ok and lov_ok


def lll(B, delta):
    """Lehrbuch-LLL in Brüchen (Größenreduktion von b_k gegen alle früheren, dann Lovász-Test, Tausch)."""
    B = [list(r) for r in B]
    n = len(B)
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            mu, r, _ = gso(B)
            q = math.floor(mu[k][j] + F(1, 2))
            if q:
                B[k] = [B[k][c] - q * B[j][c] for c in range(len(B[k]))]
        mu, r, _ = gso(B)
        if r[k] >= (delta - mu[k][k - 1] ** 2) * r[k - 1]:
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            k = max(k - 1, 1)
    return B


def det_abs(B):
    """|Determinante| exakt (Gauß mit Brüchen)."""
    n = len(B)
    M = [[F(x) for x in r] for r in B]
    d = F(1)
    for c in range(n):
        p = next((i for i in range(c, n) if M[i][c] != 0), None)
        if p is None:
            return F(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            d = -d
        d *= M[c][c]
        for i in range(c + 1, n):
            f = M[i][c] / M[c][c]
            M[i] = [M[i][j] - f * M[c][j] for j in range(n)]
    return abs(d)


# ------------------------------------------------------------------------------------------------ Aufzählung (Rekursion) und Knotenzählung nach Definition
def tree_counts(B, R2):
    """Knoten je Ebene der Aufzählung mit Radius^2 R2 (nur obere Hälfte). Ebene k (0-basiert) = Teilvektoren (x_k..x_{n-1}) mit Teilabstand^2 <= R2;
    auch die Null-Teilvektoren am Kopf zählen. Rückgabe (Zähler je Ebene, Liste der Vektoren mit Norm^2 <= R2, nicht null)."""
    n = len(B)
    mu, r, _ = gso(B)
    counts = [0] * n
    sols = []
    x = [0] * n

    def rec(k, part, nz):
        s = sum(mu[i][k] * x[i] for i in range(k + 1, n))
        rem = R2 - part
        w = math.sqrt(float(rem / r[k])) + 1e-9 if rem >= 0 else 0.0
        lo = math.floor(float(-s) - w) - 1
        hi = math.ceil(float(-s) + w) + 1
        for xv in range(max(lo, 0) if not nz else lo, hi + 1):
            p = part + (xv + s) ** 2 * r[k]
            if p > R2:
                continue
            counts[k] += 1
            x[k] = xv
            if k == 0:
                if xv != 0 or nz:
                    sols.append(tuple(sum(x[i] * B[i][c] for i in range(n)) for c in range(len(B[0]))))
            else:
                rec(k - 1, p, nz or xv != 0)
        x[k] = 0

    rec(n - 1, F(0), False)
    return counts, sols


def tree_counts_by_definition(B, R2):
    """Zweiter Weg: je Ebene k alle ganzzahligen (x_k..x_{n-1}) im Kasten durchprobieren, die Projektion pi_k(v) = v - sum_{j<k} <v,b_j*>/r_j * b_j* explizit ausrechnen
    und |pi_k(v)|^2 <= R2 prüfen. Kastengrenzen aus der Inversen der Gram-Matrix der projizierten Basisvektoren (|x_j| <= R * sqrt((G^-1)_jj))."""
    n = len(B)
    _, r, bs = gso(B)

    def proj(v, k):
        v = [F(c) for c in v]
        for j in range(k):
            f = sum(v[c] * bs[j][c] for c in range(len(v))) / r[j]
            v = [v[c] - f * bs[j][c] for c in range(len(v))]
        return v

    counts = []
    for k in range(n):
        pb = [proj(B[i], k) for i in range(k, n)]
        g = [[sum(pb[i][c] * pb[j][c] for c in range(len(pb[0]))) for j in range(len(pb))] for i in range(len(pb))]
        dim = len(pb)
        M = [[g[i][j] for j in range(dim)] + [F(int(i == j)) for j in range(dim)] for i in range(dim)]
        for c in range(dim):
            piv = next(i for i in range(c, dim) if M[i][c] != 0)
            M[c], M[piv] = M[piv], M[c]
            pv = M[c][c]
            M[c] = [v / pv for v in M[c]]
            for i in range(dim):
                if i != c and M[i][c] != 0:
                    f = M[i][c]
                    M[i] = [M[i][j] - f * M[c][j] for j in range(2 * dim)]
        ginv = [M[i][dim:] for i in range(dim)]
        bound = [math.isqrt(math.ceil(R2 * ginv[j][j])) + 1 for j in range(dim)]
        cnt = 0
        for xs in itertools.product(*[range(-bd, bd + 1) for bd in bound]):
            first = next((c for c in xs[::-1] if c != 0), 0)  # von oben (höchster Index) erste Koordinate ungleich null
            if first < 0:
                continue  # nur obere Hälfte
            v = [sum(xs[i] * pb[i][c] for i in range(dim)) for c in range(len(pb[0]))]
            if sum(c * c for c in v) <= R2:
                cnt += 1
        counts.append(cnt)
    return counts


def est_nodes(B, R2):
    """Gaußsche Heuristik: je Ebene k Volumen der k-Kugel mit Radius R durch das Kovolumen der letzten k Gram-Schmidt-Längen, halbiert (obere Hälfte)."""
    _, r, _ = gso(B)
    n = len(B)
    tot = 0.0
    for k in range(1, n + 1):
        vol = math.pi ** (k / 2) / math.gamma(k / 2 + 1) * float(R2) ** (k / 2)
        cov = 1.0
        for j in range(n - k, n):
            cov *= math.sqrt(float(r[j]))
        tot += vol / cov / 2
    return tot


