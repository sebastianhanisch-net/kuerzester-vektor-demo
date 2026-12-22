"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit dem Preset). Der Test unten stellt
sicher, dass wirklich JEDER Regler der Seitenleiste dort steht: sonst bliebe das Preset trotz Änderung markiert."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import kvk_constants as C
import kvk_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input", "text_area")


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _anderer_wert(spec, aktuell):
    """Ein Wert, der vom aktuellen verschieden ist und kein anderes Preset ergibt (Auswahl: der erste Eintrag, sonst der letzte; Zahl: Obergrenze, sonst Untergrenze; Text: eine andere Zahl)."""
    if spec.choices is not None:
        return spec.choices[0] if aktuell != spec.choices[0] else spec.choices[-1]
    if spec.lo is not None:
        return spec.hi if aktuell != spec.hi else spec.lo
    return "7" if aktuell != "7" else "9"


@pytest.fixture(scope="module")
def start():
    """Eine frisch gestartete App für die lesenden Tests (ein einziger Lauf)."""
    return _app()


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich(start):
    assert [b.label for b in start.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in start.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf(start):
    assert "st-key-kopf" in " ".join(h.proto.body for h in start.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert start.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben(start):
    assert [name for name, typ in _typen(start).items() if typ == "primary"] == [next(iter(C.PRESETS))]


def test_jeder_regler_der_seitenleiste_steht_in_setting_specs(start):
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(start.sidebar, art) if w.key}
    fehlt = schluessel - set(P.SETTING_SPECS)
    assert not fehlt, f"Regler {sorted(fehlt)} fehlen in SETTING_SPECS: ihre Änderung hebt das aktive Preset nicht auf"


def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf():
    at = _app()
    for name in C.PRESETS:
        at.sidebar.button(key=f"preset_{name}").click().run()
        assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
        at.run()
        assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


@pytest.mark.parametrize("namen", [list(C.PRESETS)[:3], list(C.PRESETS)[3:]])
def test_ein_preset_setzt_jeden_regler_auch_den_ohne_eintrag(namen):
    """Ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`): alle Regler vorher verstellen (auch die
    ausgeblendeten, über den Session State), dann anklicken; danach hat jeder den Wert des Presets bzw. den Standard und das Preset ist markiert."""
    at = _app()
    preset_key_of = {state_key: key for key, state_key in P.PRESET_KEYS.items()}
    for name in namen:
        for state_key, spec in P.SETTING_SPECS.items():
            at.session_state[state_key] = _anderer_wert(spec, at.session_state[state_key])
        at.run()
        at.sidebar.button(key=f"preset_{name}").click().run()
        assert not at.exception, [str(e) for e in at.exception]
        for state_key, spec in P.SETTING_SPECS.items():
            erwartet = C.PRESETS[name].get(preset_key_of.get(state_key), spec.default)
            assert at.session_state[state_key] == erwartet, (name, state_key)
        assert _typen(at)[name] == "primary"


@pytest.mark.parametrize("gruppe", [0, 1, 2])
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(gruppe):
    at = _app()
    schluessel = list(P.SETTING_SPECS)
    name = next(iter(C.PRESETS))
    for state_key in schluessel[gruppe::3]:
        spec = P.SETTING_SPECS[state_key]
        at.session_state[state_key] = _anderer_wert(spec, at.session_state[state_key])
        at.run()
        assert not at.exception, (state_key, [str(e) for e in at.exception])
        assert "primary" not in _typen(at).values(), state_key
        at.sidebar.button(key=f"preset_{name}").click().run()   # erneutes Anklicken markiert wieder und setzt alles zurück
        assert _typen(at)[name] == "primary", state_key
