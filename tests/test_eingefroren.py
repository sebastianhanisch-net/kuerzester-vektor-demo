"""Die eingefrorene Datei gegen den Code: Verdichtung der Rohmessung (`tools/roh_*.json`) neu gebildet, Stichproben neu gerechnet (`--check`), Zugriff auf jede Zelle."""

import json
from pathlib import Path

import pytest

import erzeuge_eingefroren as EZ
import kvk_eingefroren as FZ

ROOT = Path(__file__).resolve().parent.parent


def test_verdichtung_stimmt_mit_der_eingefrorenen_datei():
    neu = json.loads(EZ._json(EZ.erzeuge()))
    alt = json.loads((ROOT / "kvk_eingefroren.json").read_text(encoding="utf-8"))
    assert set(neu) == set(alt)
    for k in neu:
        assert neu[k] == alt[k], k


def test_check_der_eingefrorenen_datei_ist_gruen():
    geprueft, abweichungen = FZ._check()
    assert abweichungen == [] and geprueft >= 8


@pytest.mark.parametrize("t", FZ.T_KNOTEN)
def test_zugriff_auf_jede_knotenzelle(t):
    z = FZ.knoten_zelle(t)
    assert z["n"] + z["ausgelassen"] > 0 and {"lll75", "lll99", "bkz10"} <= set(z["stufen"])
    assert FZ.delta_quotient(t) >= 1


@pytest.mark.parametrize("t", FZ.T_ANTEIL)
def test_zugriff_auf_jede_anteilszelle(t):
    for delta in ("3/4", "99/100"):
        z = FZ.anteil_zelle(t, delta)
        assert 0 <= z["gleich"] <= z["n"] and z["seeds"] == 20 and 0 <= z["anteil_min"] <= z["anteil_max"] <= 1 and z["max_verhaeltnis"] >= 1


@pytest.mark.parametrize("t", FZ.T_BKZ)
def test_zugriff_auf_jede_bkzzelle(t):
    z = FZ.bkz_zelle(t)
    assert z["lll_gewinnt"] + z["bkz_gewinnt"] == z["n"] and sum(z["gewinner"].values()) == z["n"]


def test_tabellen_sind_vollstaendig_und_ohne_leere_zellen():
    for tab in (FZ.knoten_tabelle(), FZ.delta_tabelle(), FZ.anteil_tabelle(), FZ.schaetzung_tabelle(), FZ.bkz_tabelle(), FZ.zeit_tabelle()):
        assert tab and all(v not in (None, "") for zeile in tab for v in zeile.values())
        assert len({tuple(z) for z in tab}) == 1                     # gleiche Spalten in jeder Zeile


def test_mess_seeds_der_datei_sind_die_der_konstanten():
    import kvk_constants as C

    s = FZ.daten()["meta"]["seeds"]
    assert s == {"knoten": C.MESS_SEED_KNOTEN, "bkz": C.MESS_SEED_BKZ, "zeit": C.MESS_SEED_ZEIT, "anteil": C.MESS_SEED_ANTEIL, "voreinst": C.MESS_SEED_VOREIN}
