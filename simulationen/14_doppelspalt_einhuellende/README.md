# IF14 – Doppelspalt: Einfluss des Einzelspalts

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Eigenständiger Nachbau der als Anhang übergebenen Python-Datei doppelspalt_animation(1).py (313 Zeilen). Der didaktische Schwerpunkt ist die animierte Veränderung der Einhüllenden sowie das deckungsgleiche Fernfeld-Beugungsbild der beiden Einzelspalte. Ergänzung zu IF03 (allgemeiner Einzel-/Doppel-/Mehrfachspalt), keine Kopie dieser Simulation.

## Bedienung

- Animationswahl **Spaltbreite** oder **Spaltabstand**. Die ursprünglichen Voreinstellungen sind erhalten: Breite 10–40 µm bei g = 100 µm; Abstand 40–160 µm bei b = 20 µm. λ = 550 nm, a = 1 m, Schirmausschnitt ±6 cm. Die Simulation startet pausiert am ersten Originalbild, damit der Anfangszustand unmittelbar untersucht werden kann. Start setzt die sanfte periodische Änderung (Cosinus, 6,4 s bei Tempo 1) in Gang; Pause hält den aktuellen Zustand, Start setzt den Sweep fort.
- Regler und direkte Eingaben für b (Breite), g (Mittenabstand), a (Schirmabstand), λ, sichtbaren Schirmbereich und Tempo. Eingaben mit Komma oder Punkt. b ≤ g. Beim Umschalten der Animationswahl werden die originalen b/g-Presets eingestellt; die übrigen Parameter bleiben erhalten. Manuelle Änderung geometrischer Parameter pausiert den Sweep; ein erneuter Start begrenzt den animierten Wert auf den zugehörigen Sweepbereich. Der Sweep bleibt auch bei manuellen b/g-Werten kollisionsfrei. Tempo wirkt auch auf laufende Animation.
- Maßstäbliche Darstellung der Spaltöffnungen in µm; exakt gekoppelte horizontale Achse des Intensitätsprofils und des schematischen farbigen Schirmbilds.
- Einzelprofile der beiden Spalte, inkohärente Summe, kohärente Einhüllende, kohärentes Gesamtbild und Markierungen der Einzelspaltminima/Ordnungen separat schaltbar. Standardwerte setzen alle Parameter und Schalter zurück.
- Anzeige der exakten Hauptmaximumbreite zwischen den ersten Einzelspaltminima, des Abstands zur ersten nominalen Interferenzordnung und der Zahl der sichtbaren nominalen Ordnungen innerhalb der Hauptkeule. Rote ×: exakt fehlende Ordnungen; violette ○: nur stark abgeschwächte Ordnungen (Hüllkurve < 0,002, nicht exakt null).
- Direkt starten: python doppelspalt_einhuellende.py. Optional ursprüngliche CLI-Funktion: python doppelspalt_einhuellende.py --animiere abstand bzw. --save datei.gif oder --save datei.mp4 (MP4 erfordert vorhandenes FFmpeg; GIF Pillow). Export enthält die animierten Diagramme mit Legende und Kennzahlen; keine zusätzliche Installation für die interaktive GUI außer Python, NumPy, Matplotlib, Pillow, Tkinter.

## Physik und Abweichung vom Original

Gleiche kohärente, gleichmäßig beleuchtete Aperturen im idealen skalaren Fraunhofer-Fernfeld. Sinus des Beobachtungswinkels exakt: sin α = x / sqrt(x²+a²). Die beiden Spaltmitten liegen bei ±g/2. Mit s = sin α, A = sinc(b s/λ), φ = π g s/λ:

E₁ = A exp(+iφ)/2 und E₂ = A exp(−iφ)/2. E₁+E₂ = A cos φ.

Normierung jeder Kurve auf dieselbe Referenz: I₀ ist die Intensität beider kohärent offenen Spalte bei x=0. I₁/I₀ = I₂/I₀ = A²/4, inkohärent I₁+I₂ = A²/2, kohärente Hüllkurve A², gesamte kohärente Intensität A² cos²φ. Das fernfeldtypische seitlich unverschobene Einzelspaltbild beider Spalte ist damit sichtbar. **Korrektur des Originals:** dort waren die Einzelintensitäten künstlich auf A²/2 skaliert und ihre Summe als Hüllkurve bezeichnet. Die korrekten Einzel- und Summenniveaus sind jetzt explizit getrennt.

Die nominalen Interferenzordnungen erfüllen g sin α = k λ, Einzelspaltminima b sin α = m λ (m ≠ 0). Fehlende Ordnung bei exakt gemeinsamem Ort (bis numerische Rundung); nahe Unterdrückung getrennt dargestellt. Die Zahl der sichtbaren Ordnungen innerhalb der zentralen Einzelspaltkeule wird durch ganzzahlige k mit |k| < g/b und Ortsgrenzen bestimmt, nicht über die ursprüngliche Näherung int(2g/b)−1. Die Abtastung enthält exakte Ordnungen und Nullstellen; bei schmalen Streifen wird die Rasterhelligkeit pro Pixelabschnitt durch Maximalwertabtastung erhalten. Hüllkurve und Profil normieren sich nicht neu auf den sichtbaren Ausschnitt.

**Grenzen:** idealisiertes skalares Fernfeld (gegebenenfalls experimentell Fernfeldlinse erforderlich), kein Nahfeld. Die Farb- und Helligkeitsausgabe dient nur der Veranschaulichung, keine absolute Intensitätsmessung. Nominale Ordnungen sind bezeichnet; die tatsächlichen benachbarten lokalen Maxima können sich durch die Einhüllende geringfügig verschieben. Bei vielen Markierungen werden zur Übersicht nur eine begrenzte Anzahl Ordnungen numerisch beschriftet und die Anzahl übriger Paare genannt. Die Zahleneingaben sind in vorher definierten didaktisch sinnvollen Bereichen begrenzt.

## Tests

python tests/test_reference.py (unabhängige numerische Apertur-Quadratur und Grenzfälle), python tests/test_gui.py (tatsächliche Tk-Sitzung), python tests/test_entrypoint.py (X11/Direktstart), bash tests/run_gui_tests.sh (Xvfb), python tests/test_export.py (echter CLI-Export). Ergebnisse und bekannte Grenzen: TESTBERICHT.md.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/14_doppelspalt_einhuellende/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/14_doppelspalt_einhuellende/doppelspalt_einhuellende.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/14_doppelspalt_einhuellende/doppelspalt_einhuellende.py)
