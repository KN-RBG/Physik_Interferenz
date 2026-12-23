# 07 – Räumliche und zeitliche Kohärenz des Lichts

Kursstufe, JG1/JG2. Skript § 7.10 (S. 7-31/32, PDF-Seiten 37–38) und die Kohärenzbegründung in § 7.11 (S. 7-33, PDF-Seite 39). Nicht mit der späteren Dünnschichtsimulation zu verwechseln.

## Start

`python kohaerenz.py` (Python 3, NumPy, Matplotlib, Tkinter, Pillow). Die Datei enthält sämtliche Programmlogik und Grafiken, ohne weitere lokale Dateien oder Internetverbindung. Empfohlen: PC mit mindestens 1366 × 768 Bildschirmauflösung. Zahlenwerte lassen sich mit Schiebereglern oder durch Eingabe mit Komma/Punkt verändern. Eingabe mit Enter oder Fokuswechsel übernehmen.

## Räumliche Kohärenz

Ein gleichmäßig heller Beleuchtungsspalt der Breite *s* im Abstand *a* beleuchtet zwei gleich starke punktförmige Spalte mit Abstand *d*. Schirmabstand *L*, Vakuumwellenlänge λ (hier Luft näherungsweise wie Vakuum). Paraxiale, skalare Näherung:

- Phasendifferenz für Quellpunkt *u* und Schirmposition *x*: 2π*d*(*x/L + u/a*)/λ (Gesamtvorzeichen ohne Einfluss auf Intensität).
- Einzelintensität normiert auf den räumlichen Mittelwert: 1 + cos(Phasendifferenz).
- Da verschiedene Quellpunkte inkohärent sind, wird ihre Intensität **gleichgewichtet kontinuierlich integriert**. A, M, B sind nur drei illustrative Quellpunkte, keine diskrete Approximation des Mittelwerts.
- Normierte gemittelte Intensität: 1 + sinc(π*d s*/(λ*a*)) cos(2π*d x*/(λ*L*)), mit sinc(z)=sin(z)/z, sinc(0)=1.
- Sichtbarkeit *V* = |sinc(π*d s*/(λ*a*))| = (*Imax*−*Imin*)/(*Imax*+*Imin*). Die erste Nullstelle liegt bei *s₁*=λ*a/d*. Bei negativem sinc wechseln helle und dunkle Streifen ihre Lage; die Sichtbarkeit bleibt positiv.
- Konstante mittlere Intensität (Vergleich des Kontrasts, kein Helligkeitsvergleich für verschiedene Spaltbreiten). Keine Einzelspalt-Beugungshülle, kein Spektrum, keine räumlichen Korrelationen der Quelle. Geometrie ausdrücklich Schema, nicht maßstäblich.
- Punktquelle, erste Nullstelle sowie dreifache Breite (wenn erreichbar) sind Presets. Liegt die Nullstelle oberhalb des Breitenbereichs, meldet die Oberfläche dies. Bei breiter Quelle nimmt die obere Kontrasthülle ab; schwache Nebenmaxima bleiben physikalisch erhalten.

## Zeitliche Kohärenz

Modell zweier Kopien gleich langer rechteckiger Wellenzüge mit Gangunterschied Δ. Kohärenzlänge *lc* = *cτc* (Vakuum/Luft). Diagrammachse *ct* in µm stellt die Zeit als Weglänge dar. Feldkurven sind vertikal getrennt dargestellt. Bei Δ=0 liegen die Zugintervalle vollständig übereinander. Bei |Δ|≥*lc* berühren/überlappen sie nicht mit positiver Länge. Die rote Markierung im Kontrastdiagramm zeigt den eingestellten Wert.

- Normierte Hüllkurven-Autokorrelation *V*=max(0, 1−|Δ|/*lc*). Energie/Intensität außerhalb der Überlappung bleibt als nicht interferierender Hintergrund; gemittelte Intensität = 1 + *V* cos(φ + 2πΔ/λ).
- φ ist eine zusätzliche unabhängige Abtastphase (z. B. Schirmphase), kein weiterer Wellenzug-Gangunterschied. Dadurch können Maximum/Minimum bei festem Δ abgelesen werden.
- Ideales Rechteck-Hüllkurvenmodell mit optischer Trägerperioden-Mittelung, kein empirisches Spektralprofil, keine Simulation einzelner statistischer Emissionsereignisse. Reale Kohärenzfunktion hängt vom Spektrum ab.

Der automatische Parameterscan erhöht die Breite bzw. den Gangunterschied; dies ist keine physikalische Zeitrafferbewegung einer Quelle, sondern ein gekennzeichneter Vergleich statischer Zustände. Anfang setzt nur den gescannten Parameter auf null; Startwerte setzt beide Modi und Tempo vollständig zurück.

## Prüfungen

`python tests/test_model.py` und unter Linux im Projektworkspace `bash tests/run_gui_tests.sh` (virtueller X-Server). Dateien im tests-Verzeichnis dienen der Reproduktion der Prüfung; siehe TESTBERICHT.md.
