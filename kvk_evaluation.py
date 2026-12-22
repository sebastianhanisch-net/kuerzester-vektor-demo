"""Kennzahlen und Verdikte der Demo. Jedes Verdikt ist eine reine Funktion `verdict_*(…) -> (Art, Text)` mit Art in {"success", "info", "warning"};
die App ruft `getattr(st, Art)(Text)`. Zahlen im Text stammen aus den Argumenten (Messwerten) oder aus dem Beleg in der README.

Konvention: **Gitter** = Menge aller ganzzahligen Kombinationen der Basiszeilen; **Knoten** = Teilvektor der Aufzählung mit Teilabstand² ≤ R² (Zählregel im Kopf
von `kvk_enum.py`). Ein am Limit abgebrochener Wert ist eine Untergrenze („mindestens“); Faktoren daraus heißen „mindestens“ und werden nach unten gerundet.
Jeder Satz mit einer Zahl nennt Familie, t und δ."""

import math
from fractions import Fraction as F


def zahl(x, stellen=2):
    """Zahl mit deutschem Dezimalkomma und Tausenderpunkt (ganze Zahlen ohne Nachkommastellen)."""
    if isinstance(x, int) or (isinstance(x, float) and x.is_integer() and abs(x) >= 1000):
        return f"{int(x):,}".replace(",", ".")
    if isinstance(x, F):
        x = float(x)
    s = f"{x:,.{stellen}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def med_text(x):
    """Median oder Knotenzahl: ganze Werte ohne Nachkommastelle, Medianwerte mit halber Zahl („218,5“) mit einer."""
    if float(x).is_integer():
        return zahl(int(x))
    return zahl(float(x), 1)


def knoten_text(knoten, abgebrochen):
    """Knotenzahl (Median halber Zahlen mit einer Nachkommastelle); bei Abbruch als Untergrenze „≥ …“ (die gezählte Zahl ist dann Limit + 1)."""
    return ("≥ " if abgebrochen else "") + med_text(knoten)


def faktor_mindestens(zaehler, nenner, stellen=1):
    """Quotient, nach unten auf `stellen` Nachkommastellen gerundet (für „mindestens“): 200 001 ÷ 35 174 = 5,686 → 5,6."""
    if nenner <= 0:
        raise ValueError("Nenner muss positiv sein")
    f = 10 ** stellen
    return math.floor(zaehler / nenner * f) / f


def faktor_text(zaehler, nenner, untergrenze=False):
    """„Faktor 50“ beziehungsweise „mindestens Faktor 5,6“; ganze Zahlen ohne Nachkommastelle."""
    q = faktor_mindestens(zaehler, nenner) if untergrenze else zaehler / nenner
    pre = "mindestens " if untergrenze else ""
    if abs(q - round(q)) < 1e-9 or q >= 100:
        return f"{pre}Faktor {zahl(int(math.floor(q) if untergrenze else round(q)))}"
    return f"{pre}Faktor {zahl(q, 2 if not untergrenze else 1)}"


# --- Experiment 1: der Aufzählungsbaum --------------------------------------------------------------------------------------------------
def verdict_baum(name, t, basis_wahl, radius_wahl, gew, geg, limit, wahr_abgebrochen=False):
    """Knoten der gewählten Basis gegen die Basis der Definition (gleicher Radius, gleiches Limit).
    gew, geg: Wörterbücher mit `knoten` (bei Abbruch Limit + 1) und `abgebrochen`."""
    rad = "mit festem Radius λ₁²" if radius_wahl == "fest" else "mit sinkendem Radius (Startradius |b₁|²)"
    kopf = f"{name}, t = {t}, {rad}:"
    if wahr_abgebrochen:
        return "warning", f"{kopf} der kürzeste Vektor wurde nicht gefunden (Limit der Wahrheit erreicht); die Zahlen unten gelten für einen zu großen Radius."
    if basis_wahl == "Basis der Definition":
        return "info", (f"{kopf} das ist die Basis der Definition selbst: {knoten_text(gew['knoten'], gew['abgebrochen'])} Knoten"
                        f"{' (Limit ' + zahl(limit + 1) + ' erreicht)' if gew['abgebrochen'] else ''}. Wähle links eine reduzierte Basis, um sie zu vergleichen.")
    a, b = gew["knoten"], geg["knoten"]
    if geg["abgebrochen"] and gew["abgebrochen"]:
        return "info", f"{kopf} beide Aufzählungen erreichen das Limit von {zahl(limit)} Knoten; ein Vergleich ist hier nicht möglich."
    if geg["abgebrochen"]:
        return "success", (f"{kopf} {basis_wahl} braucht {zahl(a)} Knoten, die Basis der Definition mindestens {zahl(b)} (Limit erreicht): "
                           f"{faktor_text(b, a, True)} weniger Knoten.")
    if gew["abgebrochen"]:
        return "warning", f"{kopf} {basis_wahl} erreicht das Limit von {zahl(limit)} Knoten, die Basis der Definition braucht {zahl(b)}: hier hilft die Reduktion nicht."
    if a == b:
        return "info", f"{kopf} {basis_wahl} und die Basis der Definition brauchen gleich viele Knoten ({zahl(a)})."
    q = b / a
    if q >= 3:
        return "success", f"{kopf} {basis_wahl} braucht {zahl(a)} Knoten, die Basis der Definition {zahl(b)}: {faktor_text(b, a)} weniger Knoten."
    if q > 1:
        return "info", (f"{kopf} {basis_wahl} braucht {zahl(a)} Knoten, die Basis der Definition {zahl(b)}: nur Faktor {zahl(q)}, "
                        f"die Basis der Definition ist hier schon fast reduziert.")
    return "warning", f"{kopf} {basis_wahl} braucht {zahl(a)} Knoten und damit mehr als die Basis der Definition ({zahl(b)})."


# --- Experiment 2: was spart die Reduktion? ---------------------------------------------------------------------------------------------
def verdict_reduktion(t, zus, ausgelassen, limit_gegeben):
    """Median der Knoten (FEST, Radius λ₁²) je Stufe; `zus` wie `kvk_live.zusammenfassung`.
    „unverzichtbar“: die Basis der Definition erreicht in mindestens 80 % der gemessenen Instanzen das Limit und der Quotient zur LLL(99/100)-Basis ist mindestens 3;
    „hilft wenig“: Quotient unter 3; sonst „hilft deutlich“."""
    g, l = zus.get("gegeben"), zus.get("lll99")
    kopf = f"Zufalls-Multiplikatoren, m = 2³¹ − 1, t = {t}, δ = 99/100:"
    if not g or not l:
        return "info", f"{kopf} zu wenige auswertbare Instanzen ({ausgelassen} ausgelassen); Dimension oder Instanzzahl ändern."
    q = g["median"] / max(l["median"], 1)
    unter = g["untergrenze"]
    stand = (f"die Basis der Definition erreicht in {g['abgebrochen']} von {g['n']} Instanzen das Limit von {zahl(limit_gegeben)} Knoten "
             f"(Median {knoten_text(g['median'], unter)}), die LLL(99/100)-Basis braucht im Median {med_text(l['median'])} Knoten bei {l['n']} Instanzen")
    if q < 3:
        return "info", f"{kopf} die Reduktion hilft wenig: {stand}; Quotient der Mediane {zahl(q)}."
    if g["abgebrochen"] * 5 >= g["n"] * 4:
        return "success", f"{kopf} die Reduktion ist unverzichtbar: {stand}, also {faktor_text(g['median'], max(l['median'], 1), unter)} mehr Knoten ohne Reduktion."
    return "info", f"{kopf} die Reduktion hilft deutlich: {stand}; Quotient der Mediane {zahl(q)}."


# --- Experiment 3: findet LLL den kürzesten Vektor? ----------------------------------------------------------------------------------------
def verdict_falle(t, delta_text, n, gleich, laenger, ausgelassen, groesstes):
    """Anteil der Instanzen, in denen der erste Vektor der LLL(δ)-Basis ein kürzester Vektor ist (|b₁|² = λ₁²), und das größte ‖b₁‖/λ₁."""
    kopf = f"Zufalls-Multiplikatoren, m = 2³¹ − 1, t = {t}, δ = {delta_text}:"
    if n == 0:
        return "info", f"{kopf} keine Instanz auswertbar ({ausgelassen} ausgelassen)."
    zu_gross = max(0, round((groesstes - 1) * 100))
    if laenger == 0:
        zusatz = "; das gilt für diesen Lauf, nicht als Regel (siehe die Messreihe unten)" if t <= 8 else ""
        return "info", f"{kopf} in allen {n} Instanzen ist der erste Vektor der LLL-Basis ein kürzester Vektor{zusatz}."
    zusatz = ""
    if t <= 8:
        zusatz = " In dieser Dimension zeigt die Seite nur „k von N“ aus einem Lauf, keine Regel."
    return "warning", (f"{kopf} der erste Vektor der LLL-Basis ist in {laenger} von {n} Instanzen länger als der kürzeste (größtes ‖b₁‖/λ₁ = {zahl(groesstes, 3)}); "
                       f"wer LLL statt der Aufzählung nimmt, nennt νₜ dann bis zu {zu_gross} % zu groß.{zusatz}")


# --- Experiment 4: schätzen oder zählen? ----------------------------------------------------------------------------------------------------
def verdict_schaetzung(t, gmittel, k, n_zeilen):
    """Geometrisches Mittel von Schätzung ÷ Zählung (k Instanzen mit mindestens 50 gezählten Knoten ohne Abbruch)."""
    kopf = f"Zufalls-Multiplikatoren, t = {t}, LLL(99/100)-Basis:"
    if gmittel is None:
        return "info", f"{kopf} nur {k} von {n_zeilen} Instanzen haben mindestens 50 gezählte Knoten; ein Mittelwert der Schätzung ist hier nicht sinnvoll."
    if 0.8 <= gmittel <= 1.25:
        return "success", f"{kopf} Schätzung ÷ Zählung im geometrischen Mittel {zahl(gmittel)} über {k} Instanzen mit mindestens 50 Knoten: die Gaußsche Heuristik liegt hier nahe an der Zählung."
    return "warning", f"{kopf} Schätzung ÷ Zählung im geometrischen Mittel {zahl(gmittel)} über {k} Instanzen mit mindestens 50 Knoten: die Heuristik weicht hier um mehr als ein Viertel ab."


def verdict_schaetzung_einzel(name, t, geschaetzt, gezaehlt, abgebrochen):
    """Schätzung gegen Zählung an einem benannten Gitter (der Generator aus Abschnitt 1)."""
    kopf = f"{name}, t = {t}, LLL(99/100)-Basis, Radius λ₁²:"
    if abgebrochen:
        return "info", f"{kopf} die Zählung erreicht das Limit; geschätzt {zahl(geschaetzt, 3)} Knoten, gezählt mindestens {zahl(gezaehlt)}."
    if gezaehlt <= 0:
        return "info", f"{kopf} keine Knoten gezählt."
    q = geschaetzt / gezaehlt
    if q < 0.1:
        return "warning", (f"{kopf} geschätzt {zahl(geschaetzt, 5 if geschaetzt < 0.01 else 3)} Knoten, gezählt {zahl(gezaehlt)}: die Schätzung liegt um mehr als den Faktor 10 darunter. "
                           f"Deutung (nicht gemessen): λ₁ liegt weit unter dem Gauß-Radius, ein extrem kurzer Vektor.")
    if q > 10:
        return "warning", f"{kopf} geschätzt {zahl(geschaetzt, 1)} Knoten, gezählt {zahl(gezaehlt)}: die Schätzung liegt um mehr als den Faktor 10 darüber."
    return "info", f"{kopf} geschätzt {zahl(geschaetzt, 1)} Knoten, gezählt {zahl(gezaehlt)} (Verhältnis {zahl(q)})."


# --- Experiment 5: BKZ ---------------------------------------------------------------------------------------------------------------------
def verdict_bkz(t, betas, zus, ausgelassen):
    """Summe aus Block- und Aufzählknoten je Blockgröße β; „LLL gewinnt in k von N“ (β = 2 hat die kleinste oder eine gleiche Summe)."""
    kopf = f"Zufalls-Multiplikatoren, m = 2³¹ − 1, t = {t}, β bis {max(betas)}, δ = 99/100:"
    n, k = zus["n"], zus["lll_gewinnt"]
    if n == 0:
        return "info", f"{kopf} keine Instanz auswertbar ({ausgelassen} ausgelassen)."
    med = zus["median"]
    meds = ", ".join(f"β = {b}: {med_text(med[b])}" for b in betas)
    if k * 10 >= n * 7:
        return "info", (f"{kopf} das reine LLL (β = 2) gewinnt in {k} von {n} Instanzen (Mediane der Summen aus Block- und Aufzählknoten: {meds}). "
                        f"Blockknoten und Aufzählknoten sind verschieden teuer, die Summe zählt sie gleich; Zeit ist in dieser Zähleinheit nicht gemessen.")
    return "success", (f"{kopf} eine Blockgröße β > 2 gewinnt in {n - k} von {n} Instanzen, das reine LLL in {k} (Mediane der Summen: {meds}). "
                       f"Blockknoten und Aufzählknoten sind verschieden teuer, die Summe zählt sie gleich; Zeit ist in dieser Zähleinheit nicht gemessen.")
