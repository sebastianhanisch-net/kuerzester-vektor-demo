"""Gemeinsame Einrichtung: Importpfade für die Demo-Module und den unabhängigen Rechenweg `oracle_gitter.py` (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))
sys.path.insert(0, str(Path(__file__).resolve().parent))
