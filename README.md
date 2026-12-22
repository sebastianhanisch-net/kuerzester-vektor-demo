# Kürzesten Vektor aufzählen: was kostet der Beweis? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-kuerzester-vektor-demo.streamlit.app/)** (Adresse ab dem Deploy; bis dahin lokal mit `streamlit run app.py`)

Stück 3 von 7 der Linie **Gitterreduktion erklärt** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (Bereich Kombinatorik). Vorgänger ist die LLL-Reduktion (Stück 2: „LLL garantiert den kürzesten Vektor nicht“), Nachfolger ist der Fall mit einem Ziel statt dem Nullpunkt (Stück 4). Die Module `kvk_lll.py` und `kvk_enum.py` sind byteweise Kopien aus Stück 2 (`lrd_lll.py`, `lrd_enum.py`); dieses Stück ist **Besitzer** der Frage „Findet LLL den kürzesten Vektor?“ und des BKZ-Vergleichs.

**Gitter** heißt hier: die Menge aller ganzzahligen Kombinationen der Zeilen einer Basis. **Knoten** der Aufzählung ist ein Teilvektor, dessen Teilabstand² höchstens R² ist (Nullkopf zählt, nur die obere Hälfte; die Regel steht im Kopf von `kvk_enum.py`). Wird das Knotenlimit erreicht, ist die Zahl eine Untergrenze („mindestens“). Jeder Satz mit einer Zahl nennt seine Familie, sein t und sein δ; die Vorgabe der Linie ist δ = 99/100.

## Warum dieses Problem

Der kürzeste Vektor eines Gitters lässt sich exakt durch Aufzählen finden; der Aufwand hängt aber stark von der **Basis** ab, nicht nur vom Gitter. Der Spektraltest zeigt, warum man ihn braucht: der Abstand benachbarter Ebenen, auf denen die Tupel eines Kongruenzgenerators liegen, ist 1/ν_t, und ν_t² ist die Länge² des kürzesten Vektors des dualen Gitters. Die Kernfrage: **Was kostet es, diesen Vektor zu beweisen, und wie viel davon spart die Reduktion?**

## Modell

* **Spektraltest-Gitter** L*ₜ(a, m) = {s ∈ Zᵗ : s₁ + s₂a + … + sₜaᵗ⁻¹ ≡ 0 (mod m)}, Determinante m, Basis der Definition (m, 0, …, 0), (−aⁱ mod m, …, 1 an Stelle i + 1, …). ν_t² = λ₁²; S_t = ν_t²/(γ_t·m^(2/t)) für t ≤ 8 (γ_t^t = 4/3, 2, 4, 8, 64/3, 64, 256).
* **Familien** (alle erfunden oder benannt): RANDU (a = 65 539, m = 2³¹), Mini-RANDU (131, 2¹³), NR-LCG (1 664 525, 2³²), MINSTD (16 807, 2³¹ − 1); der Gegenfall a = m − 1; ein eigenes a; und die Zufalls-Multiplikatoren a ∈ {2, …, m − 2} mit m = 2³¹ − 1 (SplitMix64, `kvk_rng.py`; oberhalb von t = 10 ein reines Zufallsgitter ohne benannten Generator).
* **Reduktionsstufen:** Basis der Definition, nur Größenreduktion (|μ| ≤ 1/2), LLL(3/4), LLL(99/100), BKZ-β (eigener Code: Block-SVP durch Aufzählung im projizierten Block, Einfügen über eine Euklid-Ergänzung, LLL danach, ohne Pruning; β = 2 ist das reine LLL).
* **Wahrheit für λ₁²:** Aufzählung (Fincke/Pohst, Reihenfolge nach Schnorr/Euchner) mit sinkendem Radius; live auf der LLL(99/100)-Basis, in der eingefrorenen Reihe auf der BKZ-10-Basis mit Gegenprobe von der LLL-Basis. Jeder Vektor wird auf Kongruenz geprüft; Instanzen über dem Limit werden gemeldet und nicht gezählt (in den eingefrorenen Reihen: 0).
* **Zähleinheiten:** Aufzählknoten, Blockknoten (BKZ) und LLL-Vertauschungen werden nicht in Zeit oder in eine gemeinsame Einheit umgerechnet; nur für die Spalte „Summe“ (Gewinner im BKZ-Vergleich) zählt ein Blockknoten wie ein Aufzählknoten. Die Wanduhr steht daneben.
* **Zufalls-Seeds:** die App rechnet mit Zufalls-Seeds ab 9000 (Standard 9001); die eingefrorenen Messungen nutzen Seeds ab 10 300 000 (Knoten 10 300 000, BKZ 10 300 001, Wanduhr 10 300 002, Anteile 10 310 000 + 0…19, Voreinstellungen 10 320 000 + 0…19). Die j-te Instanz eines Seeds hat in jeder Dimension t denselben Multiplikator.

## Methodik

Fünf Abschnitte, jeder mit einem Live-Verdikt als reine Funktion in `kvk_evaluation.py`:

1. **Der Aufzählungsbaum** (live): Generator, t = 2 bis 8, Basis (Definition, Größenreduktion, LLL 3/4, LLL 99/100), Radius fest (λ₁²) oder sinkend (Start |b₁|²); Knoten je Ebene, Vektoren im Radius, ν_t², Vektor, Ebenenabstand, S_t; Limit 50 000 Knoten.
2. **Was spart die Reduktion?** (live bis t = 24, 5 bis 20 Instanzen; Basis der Definition und Größenreduktion nur an den ersten 4 Instanzen mit einem Limit, das mit t sinkt) und die eingefrorene Reihe t = 4 bis 28 samt δ-Quotienten.
3. **Falle: Findet LLL den kürzesten Vektor?** (live, δ wählbar) und die eingefrorene Reihe über 20 Zufalls-Seeds.
4. **Schätzen oder zählen?** Die Gaußsche Heuristik gegen die Zählung (live bis t = 16, eingefroren bis t = 28, dazu die Gegenfälle RANDU und a = m − 1).
5. **Falle: BKZ lohnt ab Dimension x?** (live t ≤ 20, β ≤ 8, bis 10 Instanzen; eingefroren t = 16 bis 32 mit Block- und Aufzählknoten getrennt und der Wanduhr).

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen stammen aus Läufen dieses Ordners (`tools/messen.py` → `tools/roh_*.json` → `kvk_eingefroren.json`, Ausgaben in `tools/ausgabe_*.txt`) und stehen in der Tabelle „Zahl → Test“. Es sind Zahlen dieser Familien, dieser Instanzzahlen und dieser Seeds, keine Gesetze.

| Frage | Befund |
|---|---|
| Spektraltest benannter Generatoren | t = 3: ν² = **118** (RANDU, Vektor (9, −6, 1), 1/ν = 0,0921, S₃ = 5,6·10⁻⁵), **2 322 494** (NR-LCG, S₃ = 0,698), **408 197** (MINSTD, S₃ = 0,195); RANDU t = 4 bis 9: 116, t = 10: 42; RANDU t = 2: ν² = 2 147 221 514, S₂ = 0,866 (unauffällig). |
| RANDU: Basis der Definition gegen LLL(99/100), Knoten (FEST) | t = 3: **200 gegen 4** (Faktor 50); t = 4: 2 825 gegen 6; t = 5: 36 215 gegen 11; t = 6: mindestens 200 001 gegen 16. |
| Gegenfälle der Basis (t = 8, Radius λ₁²) | a = 2: 1 583 gegen 36; a = 3: 12 651 gegen 36; **a = m − 1: 176 gegen 92** (das Gitter enthält (1, 1, 0, …), die Basis der Definition ist fast reduziert; die Größenreduktion allein bleibt bei 176). |
| Zufalls-Multiplikatoren, Knoten (FEST), Median | Basis der Definition: in jeder der 4 gemessenen Instanzen je t am Limit (**mindestens 200 001**, t = 4 bis 28); nach LLL(99/100): 5 (t = 4), 9 (8), 143 (16), 664,5 (20), 2 503 (24), 28 331,5 (28). Das heißt, an denselben 4 Instanzen gerechnet (LLL-Median dort 10 bei t = 8 und 28 331,5 bei t = 28), mindestens Faktor 20 000 bei t = 8 (200 001 ÷ 10) und mindestens Faktor 7,0 bei t = 28 (200 001 ÷ 28 331,5). Gemessen ist „unreduziert gegen reduziert“ an der ungünstigsten Basis. |
| Was bringt BKZ-10 auf der Aufzählungsseite? | Median der Knoten nach BKZ-10: 135 (t = 16), 500,5 (20), 2 002 (24), 16 326 (28), also 0,58-fach der LLL(99/100)-Zahl bei t = 28 (28 331,5). |
| Wie stark wirkt δ? (Quotient der Mediane LLL(3/4) : LLL(99/100)) | 1,0 (t = 4), 1,2 (8), 1,5 (16), 2,6 (20), 6,7 (24), 14,7 (28). Eine zweite Instanzreihe kann andere Quotienten geben (der Plan hatte 2,1 / 3,0 / 3,7 / 10,9 für t = 16 bis 28). |
| Findet LLL(99/100) den kürzesten Vektor? (20 Zufalls-Seeds, Anteil \|b₁\|² = λ₁²) | t = 4: **396 von 400** (je Seed 0,90 bis 1,00); t = 8: 373 von 400; t = 12: 343 von 400; **t = 16: 278 von 400 (0,45 bis 0,90)**; t = 20: 142 von 240; **t = 24: 84 von 160 (0,12 bis 0,75)**. Bei δ = 3/4: 320 / 233 / 165 / 88 / 37 / 13 von 400 / 400 / 400 / 400 / 240 / 160. Größtes ‖b₁‖/λ₁ bei δ = 99/100: 1,005 (t = 4) bis 1,342 (t = 20); bei δ = 3/4: bis 2,558. Der Anteil schwankt von Seed zu Seed stark: nie aus einer Einzelzelle lesen. |
| Gaußsche Heuristik (Schätzung ÷ gezählt, geometrisches Mittel, Instanzen mit mindestens 50 Knoten, LLL(99/100)-Basis) | 0,94 (t = 16, 19 Instanzen), 0,97 (t = 20, 12), 0,99 (24, 12), 1,00 (28, 8). Gegenfälle: RANDU t = 3: 0,00055 geschätzt gegen 4 gezählt; a = m − 1 (t = 8): 8,6·10⁻⁸ geschätzt gegen 92 gezählt. In diesen Messreihen trifft die Schätzung bei den Zufalls-Gittern, wo λ₁ nahe am Gauß-Radius liegt; bei RANDU t = 3 und a = m − 1 (t = 8) liegt λ₁ weit darunter und sie versagt (Deutung: wegen des kurzen Vektors, nicht getrennt gemessen). |
| BKZ: Summe aus Block- und Aufzählknoten (Median; Instanzen 12 / 10 / 8 / 6 / 4) | t = 16: β = 2 gewinnt **12 von 12** (175 gegen 433,5 bei β = 4); t = 20: **10 von 10** (567,5 gegen 822); t = 24: **6 von 8** (2 201,5 gegen 2 536; β = 4 gewinnt in 2); t = 28: β = 2 gewinnt **1 von 6**, β = 4 in 5 (13 830,5 gegen 12 597,5, also 0,91-fach); t = 32: β = 2 in 0 von 4 (134 008,5), β = 8 in 3 und β = 12 in 1, bester Median bei β = 12 (81 089). β ist nachträglich je Zelle als bester Wert gewählt. |
| Wanduhr (Reduktion plus Aufzählung, Median über 6 Instanzen × 3 Wiederholungen, belasteter Rechner) | t = 24: β = 2 0,044 s, β = 4 0,382 s, β = 8 0,381 s; t = 28: 0,166 s, 1,100 s, 0,849 s. Die Zeiten streuen zwischen Läufen um rund ein Viertel; in diesem Python-Code ist BKZ etwa 5- bis 9-fach langsamer als LLL, der Mehraufwand liegt in der Reduktion. Auf der Streamlit-Cloud nicht gemessen. |
| Voreinstellungen an 20 Zufalls-Seeds ab 10 320 000 | V3 (t = 8, 8 Instanzen): „unverzichtbar“ in 20 von 20 Seeds (Hilfetext: LLL-Median etwa 9 Knoten, Zahl der Messreihe; live hängt er vom Zufalls-Seed ab); V4 (t = 16, 20 Instanzen): der erste Vektor ist in 2 bis 11 von 20 Instanzen länger; V5 (t = 4): in 0 bis 2 von 20 (393 von 400 gleich); V6 (t = 20): β = 2 gewinnt in 18 Seeds in 10 von 10 und in 2 Seeds in 9 von 10. |

## Zahl → Test

| Zahl im README oder in der App | Test (Datei `tests/`, Art) |
|---|---|
| RANDU 118, (9, −6, 1), 15 Ebenen, a² ≡ 6a − 9, Mini-RANDU 118, kleinste Zweierpotenz | `test_handbeispiele.py::test_randu_*`, `test_mini_randu` (exakt, Kastenaufzählung als zweiter Weg) |
| 200 gegen 4 Knoten, Knoten je Ebene (2, 187, 11) und (2, 1, 1) | `test_handbeispiele.py::test_randu_baum_*` (exakt, Zählung nach der Definition als zweiter Weg); `test_oracle_kuerzester_vektor.py::test_live_baum_gegen_zaehlung_nach_der_definition` |
| Gaußsche Heuristik 0,00055 und 35,5 gegen 45 | `test_handbeispiele.py::test_gausssche_heuristik_randu`, `test_t4_gaussche_heuristik_35_5_gegen_45` (exakt gegen Brüche) |
| Kleines Gitter t = 4, m = 31, a = 7 (6 gegen 5, 45 gegen 6 Knoten, BKZ-Schritt, Euklid-Ergänzung) | `test_handbeispiele.py::test_t4_*`, `test_bkz_schritt_einfuegen`, `test_euklid_ergaenzung_3_5_bleibt_unimodular` (exakt) |
| NR-LCG 2 322 494 / 0,698, MINSTD 408 197 / 0,195 | `test_handbeispiele.py::test_nr_lcg_t3`, `test_minstd_t3` (exakt); `test_claims.py::test_spektral_namen_generatoren` (Datei) |
| RANDU t = 2, 4 bis 10: 2 147 221 514, 116, 42 | `test_handbeispiele.py::test_randu_zwei_und_vier_dimensionen`; `test_claims.py::test_spektral_namen_generatoren` |
| RANDU 2 825 / 6, 36 215 / 11, ≥ 200 001 / 16; a = 2, 3, m − 1 | `test_claims.py::test_randu_knoten_basis_der_definition_gegen_lll`, `test_zufallsfaelle_a2_a3_und_m_minus_1` (exakt, Datei); `test_eingefroren.py` rechnet Stichproben neu |
| Knoten-Mediane t = 4 bis 28, mindestens 20 000-fach (t = 8, erste 4 Instanzen), mindestens 7,0-fach (t = 28) | `test_claims.py::test_knoten_mediane_je_stufe`, `test_reduktion_unverzichtbar_*`, `test_bkz10_spart_*` (exakt aus der Datei bzw. Band) |
| δ-Quotienten 1,0 … 14,7 | `test_claims.py::test_delta_quotient_waechst_mit_t` (Band) |
| Anteile 396 / 400 … 84 / 160, je Seed, größtes Verhältnis | `test_claims.py::test_anteil_*` (exakt aus der Datei bzw. Band) |
| Schätzung ÷ gezählt 0,94 … 1,00 | `test_claims.py::test_gausssche_heuristik_trifft_die_zufallsgitter` (Band 0,005) |
| BKZ-Gewinner und Mediane der Summen | `test_claims.py::test_bkz_gewinner_je_t`, `test_bkz_aussagen_der_readme`, `test_blockknoten_und_aufzaehlknoten_stehen_getrennt` (exakt aus der Datei) |
| Wanduhr 0,044 … 1,100 s, 5- bis 9-fach | `test_claims.py::test_wanduhr_bkz_ist_in_diesem_code_nie_schneller` (Band) |
| Voreinstellungen V1 bis V6 | `test_claims.py::test_voreinstellungen_gegen_20_zufalls_seeds`, `test_preset_hilfetexte_nennen_nur_gemessene_zahlen` |
| Verdikt-Schwellen (Faktor 3, 80 %, 7 von 10, 0,8 bis 1,25, 10-fach) | `test_verdicts.py` (jede Grenze von beiden Seiten) |

## Abweichungen vom Plan und neu gemessene Zahlen

Die Zahlen des Plans sind Plan-Zahlen; alle Zahlen dieses Ordners sind mit dem gebauten Code und den Seeds ab 10 300 000 neu gemessen (andere Zufalls-Multiplikatoren als die Plan-Messung ab 303 000). Der Abstand zwischen zwei Instanzreihen derselben Familie ist groß (zum Beispiel t = 24: Median 4 532 im Plan, 2 503 hier); das zeigt, wie wenig eine Einzelreihe belegt.

| Plan | Hier | Anmerkung |
|---|---|---|
| Median LLL(99/100) t = 8: 11; t = 16: 161; t = 20: 577; t = 24: 4 532; t = 28: 35 174 | 9; 143; 664,5; 2 503; 28 331,5 | andere Instanzen (Plan-Seeds 303 000) |
| a = 2 (t = 8): 1 583 gegen 41 | 1 583 gegen 36 | die Basis der Definition stimmt; vermutlich der Zuschlag 0,5 im Radius der Plan-Messung (nicht einzeln nachgemessen), siehe die Zeile „Messzuschlag“ |
| a = m − 1: Schätzung 1,8·10⁻⁹ | 8,6·10⁻⁸ geschätzt gegen 92 gezählt (Verhältnis 9,4·10⁻¹⁰) | der Plan nannte keinen Zähler; die Aussage „weit unter 1“ bleibt |
| Anteile 99/100: 397 / 378 / 339 / 289 / 140 / 79 von 400 … 160 | 396 / 373 / 343 / 278 / 142 / 84 | andere Seeds; Muster gleich |
| δ-Quotienten 2,1 / 3,0 / 3,7 / 10,9 (t = 16 bis 28) | 1,5 / 2,6 / 6,7 / 14,7 | andere Instanzen; nur Spannen und Zählungen nennen |
| **BKZ t = 24: β > 2 gewinnt in 6 von 8 (Quotient 1,15); t = 28: 6 von 6 (3,1-fach)** | **t = 24: 2 von 8; t = 28: 5 von 6 (1,1-fach); t = 32: 4 von 4** | **die Aussage „BKZ spart ab t = 24 Knoten“ gilt hier erst ab t = 28 für die Mehrheit der Instanzen**; ein anderer BKZ-Code und andere Instanzen als in der Plan-Messung |
| Wanduhr t = 28: 0,16 s (β = 2), 0,21 s (β = 4), 0,20 s (β = 8) | 0,166 s, 1,100 s, 0,849 s | der BKZ-Code dieser Demo ist langsamer als der der Vormessung; „BKZ spart keine Zeit“ gilt in beiden |
| Voreinstellung V4 „länger in mindestens 1 und höchstens 18 von 20“ (3 bis 8 länger) | 2 bis 11 länger | Text der Voreinstellung nach der Neumessung angepasst |
| Verdikt „unverzichtbar“: gegeben in ≥ 7 von 8 Instanzen am Limit und LLL ≤ 100 Knoten | gegeben in ≥ 80 % der gemessenen Instanzen am Limit und Quotient der Mediane ≥ 3 | der Plan passt weder zu Z4 (höchstens 4 gegebene Instanzen) noch zu t = 16 und 24 (LLL-Median über 100) |
| Z4: gegebene Basis live mit Limit 50 000, höchstens 5 Instanzen | Limit je t: 50 000 (t = 4, 8), 20 000 (12), 10 000 (16), 5 000 (20), 3 000 (24); 4 Instanzen | der Aufwand je Knoten wächst mit t (gemessen 4, 22 und 88 µs bei t = 8, 16, 24) und das Aufzählungsmodul darf hier nicht geändert werden |
| Experiment 1: t = 2 bis 6 | t = 2 bis 8 | ν_t² bis t = 8 mit S_t |
| BKZ-10 in Experiment 2 live | nur in der eingefrorenen Reihe | Rechenzeit |
| Messzuschlag 0,5 im Radius | exakter Radius λ₁² | das Aufzählungsmodul aus Stück 2 prüft exakt (Brüche); der Zuschlag nahm Teilvektoren mit Teilabstand² in (λ₁², λ₁² + 0,5] zusätzlich mit, die Knotenzahlen können daher in einzelnen Zellen kleiner sein (11 → 9, 161 → 143 sind auch Instanzunterschiede) |
| V2 „21 von 21 Zufalls-Seeds“ | deterministisch (a = m − 1 hat keinen Zufall) | die Seeds ändern nichts: 176 gegen 92 immer |
| Experiment 4 (Schätzung) mit Gegenfall aus den Presets | der Gegenfall folgt dem Generator aus Abschnitt 1 | |

## Befunde beim Bau (Fehler in Plan und Code)

* Ein Test mit Nenner 0 deckte einen Fehler in `verdict_reduktion` auf (Faktor bei LLL-Median 0 teilte durch null); behoben, Test `test_reduktion_median_null_teilt_nicht_durch_null`.
* Die Verdikt-Regel „unverzichtbar“ des Plans war nicht erfüllbar (siehe Abweichungen); die gebaute Regel steht in `kvk_evaluation.py` und in `test_verdicts.py`.
* Mediane halber Zahlen (218,5) wurden zunächst auf 218 abgeschnitten (`knoten_text` mit `int()`); behoben (`med_text`).
* Die Zählung stimmt mit der Zählung nach der Definition über die Projektion überein (`tests/test_oracle_kuerzester_vektor.py`, 8 kleine Gitter t ≤ 3 und 20 Gitter t = 2 bis 4 gegen die Rekursion in Brüchen).
* Nachzuziehen in der Linie: die Plan-Aussage „BKZ spart ab t = 24 Knoten“ und die Zuschnitt-Zahlen für Stück 3 auf die neue Messung (BKZ mehrheitlich ab t = 28). Die Plan-Dateien wurden nicht geändert.

## Ehrliche Grenzen

* Alle Instanzen sind erfunden oder benannte Generatoren; kein Vergleich mit fplll oder anderen Bibliotheken, BKZ ohne Pruning und in reinem Python.
* Oberhalb von t = 10 sind die Gitter reine Zufallsgitter ohne Generator-Bedeutung; die Zahlen beschreiben diese Familie und diese Seeds.
* Die BKZ-Siegerzahlen ab t = 24 stehen auf 4 bis 8 Instanzen; β ist nachträglich je Zelle als bester Wert gewählt.
* Die Wanduhr gilt für diesen Code auf einem belasteten Rechner (6 Instanzen, 3 Wiederholungen), nicht für die Cloud.
* Nicht gemessen: t > 32, andere Moduln (2⁶¹ − 1), Pruning, weitere δ, die Laufzeit von LLL in der Cloud. Eine Deutung („weil …“) ist in der App als Deutung gekennzeichnet.
* Die Literaturangaben in der App sind nicht am Original geprüft (Lesestufe Kurzfassung beziehungsweise Gedächtnis); vor einer Veröffentlichung am Original prüfen.

## Verifikation

- **Handbeispiele** (RANDU, Mini-RANDU, Aufzählbaum t = 3 und t = 4, BKZ-Schritt, NR-LCG, MINSTD, Rechenproben) von Hand gerechnet und gegen unabhängige Bruchrechnung und Kastenaufzählung geprüft: `tests/test_handbeispiele.py`, Werkzeug `tests/oracle_gitter.py`.
- **Orakel:** λ₁² gegen Vollaufzählung im Kasten, λ₁² gleich auf drei Basen, Knoten je Ebene gegen die Zählung nach der Definition, Rekursion in Brüchen gegen die Aufzählung: `tests/test_oracle_kuerzester_vektor.py`.
- **Spektraltest-Gitter:** Basis der Definition, Kongruenz, Determinante, Hermite-Schranke, Monotonie in t, Basisunabhängigkeit von ν_t²: `tests/test_spektral.py`. **BKZ:** Block-SVP gegen Vollaufzählung im Block, Euklid-Ergänzung unimodular, Ergebnis reduziert und gleiches Gitter, β ≤ 2 gleich LLL: `tests/test_bkz.py`.
- **Randfälle:** Eingabe „eigenes a“, t = 1, a = 1, a = m − 1, m gerade und prim, Abbruch am Limit, Zusammenfassungen an der Median-Grenze: `tests/test_edge_cases.py`.
- **Verdikte und Presets:** jede Grenze von beiden Seiten (`tests/test_verdicts.py`), Presets paarweise verschieden, Permalink (`tests/test_presets.py`).
- **Zahlen:** `tests/test_claims.py`; **eingefrorene Daten:** `python kvk_eingefroren.py --check` rechnet 10 Stichproben neu, `python erzeuge_eingefroren.py` verdichtet `tools/roh_*.json` (`tests/test_eingefroren.py`).
- **Oberfläche:** AppTest je Preset, je Regler an den Grenzen, jede Fehleingabe, Worst-Case am Reglermaximum mit Zeitgrenze, Layout und Footer.
- **Kopien:** `tests/test_copies.py` prüft `kvk_lll.py`, `kvk_enum.py` und `kvk_rng.py` gegen ihre Quellen (überspringt sich, wenn die Quelle nicht daneben liegt).
- Kein Mutationstest. **333 Tests**, Laufzeit der Suite 107 s lokal (gemessen, belasteter Rechner) (seriell, Python 3.14; `pytest --collect-only -q`).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik, kein fester Port) |
| `app.py` | Streamlit-App |
| `kvk_lll.py`, `kvk_enum.py` | **Kopien** aus Stück 2: ganzzahlige LLL, Aufzählung mit Knotenzählung |
| `kvk_spektral.py` | Spektraltest-Gitter, kürzester Vektor, S_t |
| `kvk_bkz.py` | BKZ (Block-SVP, Einfügen, Zähler) |
| `kvk_schaetzung.py` | Gaußsche Heuristik |
| `kvk_live.py` | Live-Rechnungen und Messzelle (App, Läufe und Tests gemeinsam) |
| `kvk_eingefroren.py`, `kvk_eingefroren.json` | eingefrorene Messdaten, Tabellen und `--check` |
| `erzeuge_eingefroren.py` | verdichtet `tools/roh_*.json` zur JSON-Datei |
| `kvk_rng.py` | SplitMix64 (Kopie der Vorlage) |
| `kvk_constants.py`, `kvk_presets.py`, `kvk_layout.py`, `kvk_visualization.py`, `kvk_evaluation.py` | Regler, Presets, Kopf, Abbildungen, Kennzahlen und Verdikte |
| `tools/messen.py` | Messläufe (`spektral`, `gegenfaelle`, `knoten`, `anteil`, `bkz`, `zeit`, `voreinst`) |
| `tools/roh_*.json`, `tools/ausgabe_*.txt` | Rohmessung und Läufe-Ausgaben |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Tests wie oben, Orakel in `oracle_gitter.py` |

## Bewusst nicht umgesetzt

Pruning und der Vergleich mit fplll; t > 32; andere Moduln als 2³¹ − 1 für die Zufallsfamilie; die Aufzählung mit einem Ziel (Stück 4); eine Kryptografie-Deutung (nur Verweis); die Aufzählung zusammen mit der Reduktion in der Cloud-Wanduhr.

## Lokal ausführen

```
pip install -r requirements.txt
streamlit run app.py
```

Der Port wird nicht in `.streamlit/config.toml` gesetzt; wer einen festen Port braucht, nimmt `streamlit run app.py --server.port <Port>`. Tests: `python -m pytest tests -q` (`requirements-dev.txt`).

## Offene Punkte

TODO-Einbindung: Linien-Spezifikation, Footer mit Seitenlink (`set_demo_footer.py`), Website-Karte, Repo in `sebastianhanisch-net`, Deploy, Aussagenprüfung.

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html). Teil der Linie Gitterreduktion erklärt.
