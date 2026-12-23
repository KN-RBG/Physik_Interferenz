# IF05 – Michelson-Interferometer

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026. Kursstufe JG1/JG2, Skript 7.8 (S. 7-15 bis 7-25; PDF S. 21–31).

## Ausführung

`python michelson_interferometer.py` mit Python 3, Tkinter, NumPy und Matplotlib (Matplotlib nutzt Pillow für die MathText-Beschriftungen). Keine Netzwerk- oder Datenabhängigkeiten. Die Datei enthält Modell und GUI vollständig.

## Didaktik und Modell

- **Ultraschall:** Im Zentrum des Detektors gilt der doppelte Spiegelweg: δ₀ = 2Δs. Der Standard λ = 8,575 mm entspricht bei c = 343 m/s genau 40 kHz. Die Spiegelverschiebung kann vorwärts/rückwärts verändert werden. Ein frei setzbarer Messnullpunkt und der letzte vollständig durchlaufene Intensitätszyklus ermöglichen die virtuelle Bestimmung λ = 2|Δsₙ|/N; der Messwert ist modellideal und ohne Ablesefehler. N zählt volle Zyklen in beide Richtungen seit der Referenz, nicht kumulative Bewegungen bei wechselnder Richtung. Der Messnullpunkt wird bei Änderung von λ oder Bezugsphase neu gesetzt.
- **Laser:** Das Ringmodell folgt dem Lehrer-AB mit zwei kollinearen virtuellen Quellen und gleichen Amplituden in endlichem Schirmabstand. Beide Quellen bleiben vor dem Schirm, ihre axialen Abstände sind a±Δs. Der Wegunterschied für den Schirmradius ρ beträgt exakt
  δ(ρ) = √((a+Δs)²+ρ²) − √((a−Δs)²+ρ²).
  Numerisch stabile Auswertung: δ(ρ) = 4aΔs / [√((a+Δs)²+ρ²) + √((a−Δs)²+ρ²)].
  Das ist keine Kleinwinkel- oder Fernfeldnäherung. Der Schirm und der radiale Schnitt zeigen normierte Intensität mit derselben Rechnung. Bei Δs = 0 ist die Intensität überall gleich, bei größerem |Δs| oder kleinerem a werden die Ringe dichter. Bei alleiniger Vergrößerung von ρ sinkt |δ|. Die Farbe ist eine illustrative Bildschirmfarbe, keine spektral kalibrierte Wahrnehmung.
- **Beide Modi:** Phasendifferenz Δφ = 2πδ/λ + φ₀, I/Imax = (1 + cos Δφ)/2 = cos²(πδ/λ + φ₀/2). Die frei wählbare Bezugsphase umfasst die Phasenkonvention von Strahlteiler/Reflexion; φ₀ = 0 setzt gleiche Armlängen auf ein Maximum dieses Ausgangs. Ein idealer 50:50-Strahlteiler teilt die Leistung (Amplitudenfaktor 1/√2 pro Teilung); jeder zurücklaufende Arm trägt nach erneuter Teilung eine halbe Eingangsfeldamplitude bei. Der andere Ausgang ergänzt die Leistung im verlustfreien Modell, wird jedoch nicht dargestellt. Schematische Strahlengänge und virtuelle Quellen sind nicht maßstäblich.
- Start/Pause, Anfang, Startwerte, synchronisierte Schieberegler und direkte Dezimalkomma-Eingabe. Tempo 1 bedeutet einen Intensitätszyklus pro Bildschirmsekunde, nicht die tatsächliche Frequenz des Schalls/Lichts. Die Startwerte des Ringmodus zeigen bereits mehrere Ringe. Anfang setzt Δs und Messnullpunkt auf 0, Startwerte stellt alle Parameter des gewählten Modus wieder her.

## Grenzen

Optische Kohärenz und gleiche effektive Armamplituden sind idealisiert; keine Dämpfung, keine absolute Leistung, keine endliche Kohärenzlänge, keine realen Phasenfehler oder exakte Abbildung durch eine Optik. Bei sehr dicht liegenden Ringen begrenzt die Bildschirmauflösung die sichtbare Struktur; der radiale Schnitt bleibt hochauflösend. Der virtuelle Schirm wird um die optische Achse zentriert.

## Tests

`python michelson_interferometer.py --test` – Modelltests; `python tests/test_reference.py` – unabhängige hochpräzise Referenz; `bash tests/run_gui_tests.sh` – tatsächliche Tk-GUI-Tests auf Linux/Xvfb. Alternativ `python tests/test_gui.py` auf einem sichtbaren Desktop. Protokolle und Screenshots unter tests/, zusammengefasst in [TESTBERICHT.md](TESTBERICHT.md).

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/05_michelson_interferometer/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/05_michelson_interferometer/michelson_interferometer.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/05_michelson_interferometer/michelson_interferometer.py)
