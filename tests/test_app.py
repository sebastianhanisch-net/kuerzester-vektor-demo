"""End-to-end-Smoke-Test über Streamlits AppTest: lädt app.py, klickt jeden Button, fährt jeden Regler an seine Grenzen und prüft, dass kein Python-Fehler
auftritt (insbesondere `StreamlitDuplicateElementId` bei Diagrammen ohne `key=` und `StreamlitAPIException` bei Reglern mit berechneten Grenzen).

Mehrere Läufe teilen sich eine App-Instanz, damit die Suite kurz bleibt (ein AppTest-Start kostet ein Vielfaches eines weiteren Laufs, und `st.cache_data`
gilt prozessweit); der Worst-Case am Reglermaximum hat eine eigene Zeitgrenze (Timeout statt Zeit-Assertion auf der Gesamtsuite)."""

import os
import time

import pytest
from streamlit.testing.v1 import AppTest

import kvk_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _ok(at, *was):
    assert not at.exception, (*was, [str(e) for e in at.exception])


def test_app_loads_and_shows_every_section():
    at = _app()
    titel = " ".join(h.value for h in at.subheader) + " " + " ".join(h.value for h in at.markdown if h.value.startswith("##"))
    for stichwort in ("Aufzählungsbaum", "Was spart die Reduktion", "Findet LLL", "Schätzen oder zählen", "BKZ lohnt", "Wo die Annahmen enden"):
        assert stichwort in titel, stichwort
    assert len(at.get("plotly_chart")) == 5
    assert len(at.metric) >= 4 and at.title[0].value


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_every_preset_does_not_raise(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    _ok(at, name)


def test_the_new_seed_button_does_not_raise():
    at = _app()
    knopf = [b for b in at.sidebar.button if b.label.startswith("🎲")][0]
    knopf.click().run()
    _ok(at, "neuer Zufalls-Seed")
    assert C.SEED_MIN <= at.session_state["seed_input"] <= C.SEED_MAX


def test_sliders_at_their_edges_do_not_raise():
    at = _app()
    for key in ("t_baum", "inst_n", "inst_bkz"):
        for kante in ("min", "max"):
            s = at.sidebar.slider(key=key)
            wert = int(getattr(s, kante))
            s.set_value(wert).run()
            _ok(at, key, kante)
            assert at.sidebar.slider(key=key).value == wert
    at.sidebar.slider(key="t_baum").set_value(C.T_BAUM_STANDARD)
    at.sidebar.slider(key="inst_n").set_value(C.INST_STANDARD)
    at.sidebar.slider(key="inst_bkz").set_value(C.INST_BKZ_STANDARD).run()


@pytest.mark.parametrize("key,optionen", [("delta_wahl", C.DELTA_OPTIONEN), ("t_fam", C.T_FAMILIE_OPTIONEN), ("t_bkz", C.T_BKZ_OPTIONEN), ("beta_max", C.BETA_OPTIONEN)])
def test_every_choice_does_not_raise(key, optionen):
    at = _app()
    for wert in optionen:
        at.sidebar.select_slider(key=key).set_value(wert).run()
        _ok(at, key, wert)


def test_every_generator_basis_and_radius_does_not_raise():
    at = _app()
    for gen in C.GENERATOR_OPTIONEN:
        at.sidebar.selectbox(key="gen_wahl").set_value(gen).run()
        _ok(at, gen)
    at.sidebar.selectbox(key="gen_wahl").set_value("RANDU")
    for basis in C.BASIS_OPTIONEN:
        for radius in C.RADIUS_OPTIONEN:
            at.sidebar.selectbox(key="basis_wahl").set_value(basis)
            at.sidebar.radio(key="radius_wahl").set_value(radius).run()
            _ok(at, basis, radius)


def test_own_multiplier_input_never_raises():
    """Eigenes a: Fehleingaben (leer, Buchstaben, null, m, zu lang, negativ), die Grenzen 1 und m − 1 und eine große Zahl."""
    at = _app()
    at.sidebar.selectbox(key="gen_wahl").set_value("eigenes a").run()
    for text in ["", "abc", "0", "2147483647", "9" * 20, "-3", "1", "2147483646", "1103515245", "1 103 515 245"]:
        at.sidebar.text_input(key="a_frei").set_value(text).run()
        _ok(at, text)
    at.sidebar.text_input(key="a_frei").set_value("abc").run()
    assert len(at.error) == 1 and "natürliche Zahl" in at.error[0].value


def test_worst_case_at_the_slider_maximum_stays_within_the_time_limit():
    """Alle Regler am Maximum, die langsamste Wahl (t = 24 mit 20 Instanzen, t = 8 im Baum mit Basis der Definition, BKZ in t = 20 mit β ≤ 8 und 10 Instanzen):
    unter 120 Sekunden lokal ohne gefüllten Zwischenspeicher (Cloud mal 3)."""
    at = _app()
    at.sidebar.slider(key="t_baum").set_value(C.T_BAUM_MAX)
    at.sidebar.selectbox(key="basis_wahl").set_value("Basis der Definition")
    at.sidebar.slider(key="inst_n").set_value(C.INST_MAX)
    at.sidebar.select_slider(key="t_fam").set_value(C.T_FAMILIE_OPTIONEN[-1])
    at.sidebar.select_slider(key="delta_wahl").set_value("3/4")
    at.sidebar.select_slider(key="t_bkz").set_value(C.T_BKZ_OPTIONEN[-1])
    at.sidebar.select_slider(key="beta_max").set_value(C.BETA_OPTIONEN[-1])
    at.sidebar.slider(key="inst_bkz").set_value(C.INST_BKZ_MAX)
    at.sidebar.number_input(key="seed_input").set_value(C.SEED_MAX)
    start = time.time()
    at.run()
    dauer = time.time() - start
    _ok(at)
    assert dauer < 120, dauer
