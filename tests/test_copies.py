"""Kopien: `kvk_lll.py` und `kvk_enum.py` sind byteweise Kopien aus Stück 2 (`lll-reduktion-demo`: `lrd_lll.py`, `lrd_enum.py`), `kvk_rng.py` ist die Kopie der Vorlage
`rng_splitmix64_exact.py` aus dem Website-Repo. Nur Dateiname und Präfix dürfen sich unterscheiden. Fehlt die Quelle (CI ohne Nachbar-Ordner), überspringt sich der Vergleich;
die Kopie wird dann durch ihre eigenen Tests (Orakel, Handbeispiele) gesichert."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROJEKTE = ROOT.parent
QUELLEN = {
    "kvk_lll.py": PROJEKTE / "lll-reduktion-demo" / "lrd_lll.py",
    "kvk_enum.py": PROJEKTE / "lll-reduktion-demo" / "lrd_enum.py",
    "kvk_rng.py": PROJEKTE / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py",
}


def _normiert(text: str) -> str:
    """Präfix `lrd_` → `kvk_` und Zeilenenden; sonst unverändert."""
    return text.replace("\r\n", "\n").replace("lrd_", "kvk_")


@pytest.mark.parametrize("kopie,quelle", list(QUELLEN.items()))
def test_kopie_ist_gleich_der_quelle_bis_auf_das_praefix(kopie, quelle):
    if not quelle.exists():
        pytest.skip(f"Quelle {quelle.name} liegt nicht neben der Demo")
    a = _normiert((ROOT / kopie).read_text(encoding="utf-8"))
    b = _normiert(quelle.read_text(encoding="utf-8"))
    assert a == b, f"{kopie} weicht von {quelle.name} ab: nicht ändern, sondern in der Quelle ändern und neu kopieren"


def test_kvk_rng_stimmt_mit_lrd_rng_ueberein():
    quelle = PROJEKTE / "lll-reduktion-demo" / "lrd_rng.py"
    if not quelle.exists():
        pytest.skip("lrd_rng.py liegt nicht neben der Demo")
    assert _normiert((ROOT / "kvk_rng.py").read_text(encoding="utf-8")) == _normiert(quelle.read_text(encoding="utf-8"))


def test_die_kopien_nennen_ihre_schnittstelle():
    import kvk_enum as E
    import kvk_lll as L

    assert callable(E.aufzaehlen) and callable(L.lll) and callable(L.groessenreduktion)
    assert "limit" in E.aufzaehlen.__code__.co_varnames and "verlauf" in L.lll.__code__.co_varnames
