"""Presets und Permalink: Vollständigkeit, gültige Werte, Standardzustand = erstes Preset, Presets untereinander verschieden, Adresszeile (Begrenzen, Ignorieren)."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import kvk_constants as C
import kvk_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert preset, name
        assert C.PRESET_HELP[name]


def test_preset_values_are_valid_choices_and_inside_bounds():
    for name, preset in C.PRESETS.items():
        for key, wert in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            if spec.choices is not None:
                assert wert in spec.choices, (name, key)
            if spec.lo is not None:
                assert spec.lo <= wert <= spec.hi, (name, key)


def test_setting_specs_cover_every_preset_key_and_defaults_are_valid():
    assert set(P.PRESET_KEYS.values()) <= set(P.SETTING_SPECS)
    for key, spec in P.SETTING_SPECS.items():
        if spec.choices is not None:
            assert spec.default in spec.choices, key
        if spec.lo is not None:
            assert spec.lo <= spec.default <= spec.hi, key
    assert len({spec.url_param for spec in P.SETTING_SPECS.values()}) == len(P.SETTING_SPECS)      # keine doppelte Adressen-Kurzform


def test_default_preset_equals_the_default_settings():
    erstes = C.PRESETS[next(iter(C.PRESETS))]
    for key, wert in erstes.items():
        assert P.SETTING_SPECS[P.PRESET_KEYS[key]].default == wert, key


def test_presets_are_pairwise_different_settings_vectors():
    """Zwei Presets mit demselben Reglerzustand würden einander verdecken (`aktives_preset` findet nur das erste)."""
    vektoren = []
    for preset in C.PRESETS.values():
        inv = {state: preset.get(key) for key, state in P.PRESET_KEYS.items()}
        vektoren.append(tuple(P.SETTING_SPECS[s].default if inv.get(s) is None else inv[s] for s in P.SETTING_SPECS))
    assert len(set(vektoren)) == len(vektoren)


def test_seed_range_is_the_agreed_one():
    """Zufalls-Seed der App ab 9000 (9001 Standard); die Mess-Seeds der Demo liegen ab 10 300 000: kein Überlapp."""
    assert (C.SEED_MIN, C.SEED_STANDARD) == (9000, 9001)
    assert C.SEED_MAX < C.MESS_SEED_KNOTEN


def test_t_familie_standard_ist_kein_preset_wert_von_v3():
    assert C.T_FAM_STANDARD not in {p["t_fam"] for p in C.PRESETS.values() if "t_fam" in p}
    assert C.T_FAM_STANDARD in C.T_FAMILIE_OPTIONEN and set(C.LIMIT_GEGEBEN_LIVE) == set(C.T_FAMILIE_OPTIONEN)


# --------------------------------------------------------------------------------------------------------------------------- Permalink
def _mit_adresse(**qp):
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in qp.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_permalink_uebernimmt_werte_und_begrenzt_sie():
    at = _mit_adresse(tb="5", tf="8", i="500", ib="1", g="MINSTD", bw="LLL 3/4", rw="sinkend", d="3/4", seed="12345", tk="12", b="4")
    s = at.session_state
    assert (s["t_baum"], s["t_fam"], s["inst_n"], s["inst_bkz"]) == (5, 8, C.INST_MAX, C.INST_BKZ_MIN)       # 500 → Obergrenze, 1 → Untergrenze
    assert (s["gen_wahl"], s["basis_wahl"], s["radius_wahl"], s["delta_wahl"], s["seed_input"], s["t_bkz"], s["beta_max"]) == ("MINSTD", "LLL 3/4", "sinkend", "3/4", 12345, 12, 4)


def test_permalink_ignoriert_unbekannte_und_kaputte_werte():
    at = _mit_adresse(g="gibt es nicht", tf="13", tb="abc", d="1/2", rw="mittel")
    s = at.session_state
    assert (s["gen_wahl"], s["t_fam"], s["t_baum"], s["delta_wahl"], s["radius_wahl"]) == ("RANDU", C.T_FAM_STANDARD, C.T_BAUM_STANDARD, "99/100", "fest")


def test_adresszeile_spiegelt_die_konfiguration():
    at = _mit_adresse()
    qp = {k: v for k, v in at.query_params.items()}
    for spec in P.SETTING_SPECS.values():
        assert spec.url_param in qp, spec.url_param
