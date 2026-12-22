"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Schwelle inklusive/exklusive und jede genannte Zahl.

Ein Verdikt ist eine reine Funktion `verdict_*(…) -> (Art, Text)`; getestet wird jeder Zweig, jede Grenze (an der Grenze und knapp darüber/darunter) und jede Zahl im Text."""

import pytest

import kvk_evaluation as V


def _z(median, abgebrochen=0, n=4, untergrenze=None):
    return {"median": median, "abgebrochen": abgebrochen, "n": n, "max": median, "untergrenze": abgebrochen * 2 >= n if untergrenze is None else untergrenze}


# --------------------------------------------------------------------------------------------------------------------------- Hilfsfunktionen
def test_zahl_deutsche_schreibweise():
    assert V.zahl(200) == "200" and V.zahl(200001) == "200.001" and V.zahl(2.9) == "2,90" and V.zahl(0.00055196, 5) == "0,00055"
    assert V.zahl(1086.5) == "1.086,50" and V.zahl(12345.0) == "12.345" and V.zahl(5.0) == "5,00"


def test_knoten_text_untergrenze():
    assert V.knoten_text(200001, True) == "≥ 200.001" and V.knoten_text(200, False) == "200"


def test_faktor_mindestens_rundet_nach_unten():
    assert V.faktor_mindestens(200001, 35174) == 5.6          # 5,686 → 5,6, nicht 5,7
    assert V.faktor_mindestens(10, 3) == 3.3
    assert V.faktor_mindestens(6, 3) == 2.0
    with pytest.raises(ValueError):
        V.faktor_mindestens(1, 0)


def test_faktor_text():
    assert V.faktor_text(200, 4) == "Faktor 50"
    assert V.faktor_text(11, 4) == "Faktor 2,75"
    assert V.faktor_text(200001, 35174, True) == "mindestens Faktor 5,6"
    assert V.faktor_text(200001, 5, True) == "mindestens Faktor 40.000"
    assert V.faktor_text(200000, 5, True) == "mindestens Faktor 40.000"


# --------------------------------------------------------------------------------------------------------------------------- Abschnitt 1
def _b(knoten, abgebrochen=False):
    return {"knoten": knoten, "abgebrochen": abgebrochen}


def test_baum_wahrheit_nicht_gefunden_ist_eine_warnung():
    assert V.verdict_baum("RANDU", 3, "LLL 99/100", "fest", _b(4), _b(200), 50_000, wahr_abgebrochen=True)[0] == "warning"


def test_baum_basis_der_definition_selbst():
    kind, text = V.verdict_baum("RANDU", 3, "Basis der Definition", "fest", _b(200), _b(200), 50_000)
    assert kind == "info" and "200 Knoten" in text and "RANDU, t = 3, mit festem Radius λ₁²" in text
    kind, text = V.verdict_baum("RANDU", 6, "Basis der Definition", "fest", _b(50_001, True), _b(50_001, True), 50_000)
    assert kind == "info" and "≥ 50.001 Knoten (Limit 50.001 erreicht)" in text


def test_baum_randu_200_gegen_4_knoten():
    kind, text = V.verdict_baum("RANDU", 3, "LLL 99/100", "fest", _b(4), _b(200), 50_000)
    assert kind == "success" and "4 Knoten, die Basis der Definition 200" in text and "Faktor 50 weniger Knoten" in text


def test_baum_schwelle_faktor_3_ist_inklusive():
    assert V.verdict_baum("x", 3, "LLL 99/100", "fest", _b(10), _b(30), 50_000)[0] == "success"
    kind, text = V.verdict_baum("x", 3, "LLL 99/100", "fest", _b(10), _b(29), 50_000)
    assert kind == "info" and "nur Faktor 2,90" in text


def test_baum_gleich_und_schlechter():
    kind, text = V.verdict_baum("x", 3, "LLL 99/100", "fest", _b(7), _b(7), 50_000)
    assert kind == "info" and "gleich viele Knoten (7)" in text
    kind, text = V.verdict_baum("x", 3, "LLL 99/100", "fest", _b(10), _b(8), 50_000)
    assert kind == "warning" and "mehr als die Basis der Definition (8)" in text


def test_baum_limit_zweige():
    kind, text = V.verdict_baum("x", 8, "LLL 99/100", "fest", _b(35_174), _b(200_001, True), 200_000)
    assert kind == "success" and "mindestens 200.001" in text and "mindestens Faktor 5,6 weniger Knoten" in text
    kind, text = V.verdict_baum("x", 8, "LLL 99/100", "fest", _b(50_001, True), _b(30), 50_000)
    assert kind == "warning" and "Limit von 50.000" in text
    kind, text = V.verdict_baum("x", 8, "LLL 99/100", "fest", _b(50_001, True), _b(50_001, True), 50_000)
    assert kind == "info" and "ein Vergleich ist hier nicht möglich" in text


def test_baum_sinkender_radius_wird_genannt():
    assert "sinkendem Radius" in V.verdict_baum("x", 3, "LLL 99/100", "sinkend", _b(4), _b(200), 50_000)[1]


# --------------------------------------------------------------------------------------------------------------------------- Abschnitt 2
def test_reduktion_unverzichtbar_nennt_jede_zahl():
    zus = {"gegeben": _z(200001, 4, 4, True), "lll99": _z(9, 0, 8, False)}
    kind, text = V.verdict_reduktion(8, zus, 0, 50_000)
    assert kind == "success" and "unverzichtbar" in text
    assert "t = 8" in text and "δ = 99/100" in text and "in 4 von 4 Instanzen das Limit von 50.000" in text
    assert "Median ≥ 200.001" in text and "im Median 9 Knoten bei 8 Instanzen" in text and "mindestens Faktor 22.222 mehr Knoten ohne Reduktion" in text


def test_reduktion_schwelle_80_prozent_am_limit_inklusive():
    l = _z(9, 0, 8, False)
    assert V.verdict_reduktion(8, {"gegeben": _z(200001, 4, 5, True), "lll99": l}, 0, 50_000)[0] == "success"       # 4 von 5 = 80 %
    kind, text = V.verdict_reduktion(8, {"gegeben": _z(200001, 3, 5, True), "lll99": l}, 0, 50_000)              # 3 von 5 = 60 %
    assert kind == "info" and "hilft deutlich" in text and "in 3 von 5 Instanzen" in text


def test_reduktion_schwelle_quotient_3_ist_inklusive():
    assert V.verdict_reduktion(8, {"gegeben": _z(30, 0, 4, False), "lll99": _z(10, 0, 8, False)}, 0, 50_000)[0] == "info"
    kind, text = V.verdict_reduktion(8, {"gegeben": _z(30, 0, 4, False), "lll99": _z(10, 0, 8, False)}, 0, 50_000)
    assert "hilft deutlich" in text and "Quotient der Mediane 3,00" in text
    kind, text = V.verdict_reduktion(8, {"gegeben": _z(29.5, 0, 4, False), "lll99": _z(10, 0, 8, False)}, 0, 50_000)
    assert kind == "info" and "hilft wenig" in text and "Quotient der Mediane 2,95" in text


def test_reduktion_ohne_auswertbare_instanzen():
    kind, text = V.verdict_reduktion(8, {}, 3, 50_000)
    assert kind == "info" and "3 ausgelassen" in text
    assert V.verdict_reduktion(8, {"gegeben": _z(5), "lll99": None}, 0, 50_000)[0] == "info"


def test_reduktion_median_null_teilt_nicht_durch_null():
    kind, _ = V.verdict_reduktion(8, {"gegeben": _z(200001, 4, 4, True), "lll99": _z(0, 0, 4, False)}, 0, 50_000)
    assert kind == "success"


# --------------------------------------------------------------------------------------------------------------------------- Abschnitt 3
def test_falle_keine_instanz():
    kind, text = V.verdict_falle(16, "99/100", 0, 0, 0, 5, 1.0)
    assert kind == "info" and "5 ausgelassen" in text


def test_falle_alle_gleich():
    kind, text = V.verdict_falle(16, "99/100", 20, 20, 0, 0, 1.0)
    assert kind == "info" and "in allen 20 Instanzen" in text and "gilt für diesen Lauf" not in text
    kind, text = V.verdict_falle(8, "99/100", 20, 20, 0, 0, 1.0)
    assert "gilt für diesen Lauf, nicht als Regel" in text


def test_falle_laenger_nennt_zahlen_und_prozent():
    kind, text = V.verdict_falle(16, "99/100", 20, 12, 8, 0, 1.206)
    assert kind == "warning" and "in 8 von 20 Instanzen länger" in text and "= 1,206" in text and "bis zu 21 % zu groß" in text
    assert "t = 16" in text and "δ = 99/100" in text and "keine Regel" not in text
    assert "keine Regel" in V.verdict_falle(4, "99/100", 20, 19, 1, 0, 1.2)[1]


def test_falle_prozent_bei_grenzwerten():
    assert "bis zu 0 % zu groß" in V.verdict_falle(16, "3/4", 20, 19, 1, 0, 1.0)[1]
    assert "bis zu 100 % zu groß" in V.verdict_falle(16, "3/4", 20, 19, 1, 0, 2.0)[1]


# --------------------------------------------------------------------------------------------------------------------------- Abschnitt 4
def test_schaetzung_schwellen_inklusive():
    assert V.verdict_schaetzung(16, 0.8, 18, 20)[0] == "success"
    assert V.verdict_schaetzung(16, 1.25, 18, 20)[0] == "success"
    assert V.verdict_schaetzung(16, 0.79, 18, 20)[0] == "warning"
    assert V.verdict_schaetzung(16, 1.26, 18, 20)[0] == "warning"


def test_schaetzung_text_und_zu_wenige_instanzen():
    kind, text = V.verdict_schaetzung(16, 0.956, 20, 20)
    assert "t = 16" in text and "0,96" in text and "über 20 Instanzen" in text
    kind, text = V.verdict_schaetzung(16, None, 3, 20)
    assert kind == "info" and "nur 3 von 20 Instanzen" in text


def test_schaetzung_einzel_zweige():
    kind, text = V.verdict_schaetzung_einzel("RANDU", 3, 0.00055196, 4, False)
    assert kind == "warning" and "geschätzt 0,00055 Knoten, gezählt 4" in text and "Deutung (nicht gemessen)" in text
    assert V.verdict_schaetzung_einzel("x", 3, 0.4, 4, False)[0] == "info"                  # Verhältnis genau 0,1: nicht darunter
    assert V.verdict_schaetzung_einzel("x", 3, 0.39, 4, False)[0] == "warning"
    assert V.verdict_schaetzung_einzel("x", 3, 40.0, 4, False)[0] == "info"                 # Verhältnis genau 10: nicht darüber
    kind, text = V.verdict_schaetzung_einzel("x", 3, 41.0, 4, False)
    assert kind == "warning" and "um mehr als den Faktor 10 darüber" in text
    kind, text = V.verdict_schaetzung_einzel("x", 3, 35.5, 45, False)
    assert kind == "info" and "geschätzt 35,5 Knoten, gezählt 45" in text and "Verhältnis 0,79" in text
    kind, text = V.verdict_schaetzung_einzel("x", 3, 1.0, 200_001, True)
    assert kind == "info" and "mindestens 200.001" in text
    assert "keine Knoten" in V.verdict_schaetzung_einzel("x", 3, 1.0, 0, False)[1]


# --------------------------------------------------------------------------------------------------------------------------- Abschnitt 5
def _bz(n, k, med=None):
    return {"n": n, "lll_gewinnt": k, "median": med or {2: 662, 4: 1086.5, 8: 1859.5}}


def test_bkz_schwelle_7_von_10_inklusive():
    kind, text = V.verdict_bkz(20, [2, 4, 8], _bz(10, 7), 0)
    assert kind == "info" and "in 7 von 10 Instanzen" in text
    kind, text = V.verdict_bkz(20, [2, 4, 8], _bz(10, 6), 0)
    assert kind == "success" and "in 4 von 10" in text and "das reine LLL in 6" in text


def test_bkz_text_nennt_mediane_und_einheiten():
    _, text = V.verdict_bkz(20, [2, 4, 8], _bz(10, 10), 0)
    assert "t = 20" in text and "β bis 8" in text and "β = 2: 662" in text and "β = 4: 1.086,5" in text and "β = 8: 1.859,5" in text
    assert "verschieden teuer" in text and "Zeit ist in dieser Zähleinheit nicht gemessen" in text


def test_bkz_keine_instanz():
    kind, text = V.verdict_bkz(20, [2, 4], _bz(0, 0), 2)
    assert kind == "info" and "2 ausgelassen" in text


def test_med_text_ganze_und_halbe_werte():
    assert V.med_text(9) == "9" and V.med_text(34.0) == "34" and V.med_text(218.5) == "218,5" and V.med_text(1086.5) == "1.086,5" and V.med_text(200001) == "200.001"
    assert V.knoten_text(218.5, False) == "218,5" and V.knoten_text(200001.0, True) == "≥ 200.001"
