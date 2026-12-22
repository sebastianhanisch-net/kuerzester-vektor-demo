"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Gitter = Menge aller ganzzahligen Kombinationen der Zeilen einer Basis. Spektraltest-Gitter L*ₜ(a, m): alle s mit s₁ + s₂·a + … + sₜ·aᵗ⁻¹ ≡ 0 (mod m).
Zähleinheit der Aufzählung ist der **Knoten** (Teilvektor mit Teilabstand² ≤ R², Zählregel im Kopf von `kvk_enum.py`); die Blockknoten der BKZ-Reduktion
zählen für sich."""

M31 = (1 << 31) - 1          # Modul der Zufalls-Multiplikator-Familie (prim)

# --- Reglerwerte --------------------------------------------------------------------------------------------------------------------------
GENERATOR_OPTIONEN = ("RANDU", "Mini-RANDU", "NR-LCG", "MINSTD", "a = m − 1 (Gegenfall)", "eigenes a")
GENERATOR_WERTE = {
    "RANDU": (65539, 1 << 31),
    "Mini-RANDU": (131, 1 << 13),
    "NR-LCG": (1664525, 1 << 32),
    "MINSTD": (16807, M31),
    "a = m − 1 (Gegenfall)": (M31 - 1, M31),
}
A_FREI_STANDARD = "1103515245"     # Vorbelegung des Feldes „eigenes a“ (m = 2³¹ − 1)
A_FREI_MAX_ZIFFERN = 12
T_BAUM_MIN, T_BAUM_MAX, T_BAUM_STANDARD = 2, 8, 3
BASIS_OPTIONEN = ("Basis der Definition", "nur Größenreduktion", "LLL 3/4", "LLL 99/100")
RADIUS_OPTIONEN = ("fest", "sinkend")
DELTA_OPTIONEN = ("3/4", "9/10", "99/100")
T_FAMILIE_OPTIONEN = (4, 8, 12, 16, 20, 24)     # live bis t = 24 (Plan Z4); darüber nur eingefroren
T_FAM_STANDARD = 12                              # kein Preset-Wert: V3 (t = 8) unterscheidet sich so vom Standardzustand, der zu V1 gehört
INST_MIN, INST_MAX, INST_STANDARD = 5, 20, 8
T_BKZ_OPTIONEN = (12, 16, 20)
T_BKZ_STANDARD = 16
BETA_STANDARD = 8
BETA_OPTIONEN = (4, 8)
INST_BKZ_MIN, INST_BKZ_MAX, INST_BKZ_STANDARD = 4, 10, 6
SEED_MIN, SEED_MAX, SEED_STANDARD = 9000, 999999, 9001   # Abstimmung der App ab 9000; die Mess-Seeds liegen ab 10 300 000

# --- Rechengrenzen (Knoten) ---------------------------------------------------------------------------------------------------------------
LIMIT_BAUM = 50_000          # Aufzählung im Baum-Experiment: Knoten Nummer 50 001 bricht ab, alle Zahlen sind dann Untergrenzen
# Basis der Definition und Größenreduktion live: je Instanz ein Knotenlimit, das mit t sinkt (der Aufwand je Knoten wächst mit t; gemessen 4, 22 und 88 µs bei t = 8, 16, 24)
LIMIT_GEGEBEN_LIVE = {4: 50_000, 8: 50_000, 12: 20_000, 16: 10_000, 20: 5_000, 24: 3_000}
GEGEBEN_INST_MAX = 4
LIMIT_REDUZIERT_LIVE = 200_000   # LLL- und BKZ-Basis live; ein Wert darüber heißt „mindestens“
LIMIT_WAHR_LIVE = 200_000        # Aufzählung des kürzesten Vektors (Wahrheit); Instanzen darüber werden gemeldet und nicht mitgezählt
LIMIT_GEGEBEN_FROZEN = 200_000   # eingefrorene Messreihe: „gegeben“
LIMIT_REDUZIERT_FROZEN = 2_000_000
LIMIT_BLOCK = 200_000            # je Block-Aufzählung der BKZ-Reduktion
SCHAETZUNG_MIN_KNOTEN = 50       # Instanzen mit mindestens so vielen gezählten Knoten gehen in die Gaußsche Heuristik

# Komplexität am Reglermaximum (DEMO-PLAYBOOK §1c): LLL in ganzen Zahlen etwa O(t⁴ · log B) Operationen; Aufzählung bis t = 24 mit Knotenlimit
# (höchstens LIMIT_WAHR_LIVE Knoten je Instanz, je Knoten einige Mikrosekunden); BKZ in t ≤ 20: je Runde t − 1 Block-Aufzählungen der Dimension β ≤ 8.

# --- Mess-Seeds der eingefrorenen Reihen (Stück 3: 10 000 000 + 100 000·3) --------------------------------------------------------------------
MESS_SEED_KNOTEN = 10_300_000
MESS_SEED_BKZ = 10_300_001
MESS_SEED_ZEIT = 10_300_002
MESS_SEED_ANTEIL = 10_310_000     # + s, s = 0 … 19
MESS_SEED_VOREIN = 10_320_000     # + s, s = 0 … 19: Abstimmung der Voreinstellungen

# --- Farben -------------------------------------------------------------------------------------------------------------------------------
COLOR_GEGEBEN = "#b04a3a"
COLOR_REDUZIERT = "#2F6B65"
COLOR_GRAU = "rgba(150,150,150,0.55)"
COLOR_LINIE = "#4c78a8"

# --- Presets: jeder Eintrag setzt nur die genannten Regler, alle übrigen stehen auf ihrem Standard ---------------------------------------------
PRESETS = {
    "V1: RANDU in drei Dimensionen": {"gen": "RANDU", "t_baum": 3, "basis": "LLL 99/100", "radius": "fest"},
    "V2: Gegenfall a = m − 1": {"gen": "a = m − 1 (Gegenfall)", "t_baum": 8, "basis": "LLL 99/100", "radius": "fest"},
    "V3: Reduktion unverzichtbar (t = 8)": {"t_fam": 8, "inst": 8},
    "V4: LLL findet nicht immer (t = 16)": {"t_fam": 16, "inst": 20, "delta": "99/100"},
    "V5: LLL in t = 4": {"t_fam": 4, "inst": 20, "delta": "99/100"},
    "V6: BKZ lohnt noch nicht (t = 20)": {"t_bkz": 20, "beta_max": 8, "inst_bkz": 10},
}
PRESET_HELP = {
    "V1: RANDU in drei Dimensionen": "Der Zufallsgenerator RANDU (a = 65 539, m = 2³¹), t = 3, Radius λ₁² = 118: die Basis der Definition braucht 200 Knoten, die LLL(99/100)-Basis 4.",
    "V2: Gegenfall a = m − 1": "a = m − 1 (m = 2³¹ − 1), t = 8: die Basis der Definition enthält schon den kurzen Vektor (1, 1, 0, …) und ist fast reduziert; die Reduktion spart hier wenig (176 gegen 92 Knoten).",
    "V3: Reduktion unverzichtbar (t = 8)": "Zufalls-Multiplikatoren, t = 8, 8 Instanzen: die Basis der Definition erreicht in den ersten 4 Instanzen das Knotenlimit (so in allen 20 Zufalls-Seeds der Abstimmung), die LLL-Basis braucht in der Messreihe im Median 9 Knoten (live hängt der Median vom Zufalls-Seed ab).",
    "V4: LLL findet nicht immer (t = 16)": "Zufalls-Multiplikatoren, t = 16, 20 Instanzen, δ = 99/100: in 20 von 20 Zufalls-Seeds der Abstimmung ist der erste Vektor der LLL-Basis in mindestens 2 und höchstens 11 von 20 Instanzen länger als der kürzeste.",
    "V5: LLL in t = 4": "Dieselbe Frage in t = 4: in den 20 Zufalls-Seeds der Abstimmung ist der erste Vektor in 0 bis 2 von 20 Instanzen länger als der kürzeste; die Seite zeigt nur „k von N“, keine Regel.",
    "V6: BKZ lohnt noch nicht (t = 20)": "t = 20, 10 Instanzen, β bis 8: in Block- plus Aufzählknoten gewinnt das reine LLL (β = 2) in 18 von 20 Zufalls-Seeds der Abstimmung in allen 10 Instanzen, in den übrigen 2 in 9 von 10.",
}
