# IF06 – Wellenoptik, Fermat und Cornu-Spirale – HTML-Version (JG1/JG2)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `simulation.html` lokal speichern und in einem modernen Browser öffnen. Alles ist in dieser einen Datei enthalten; kein Netzwerkzugriff für die Simulation. Der Portal-Link benötigt nur beim Anklicken eine Verbindung.

## Bedienung

Drei Geometrien: direkter Weg durch ein Fenster, Reflexion an ebener Fläche, Brechung an Grenzfläche. Verändere Quelle/Ziel über die Ortskoordinaten, Fensterbreite/Mitte, Wellenlänge, Stützstellenzahl und bei Brechung die Indizes. Klick auf Grenzflächennähe verschiebt das Fenster; Zentrier-Preset richtet auf den stationären Weg aus.

„Aufbauen“ entwickelt die Zeigerkette, „Vollständig“ zeigt sie ganz. Aufbau kann direkt oder per Slider eingestellt werden. Genau der zuletzt addierte Weg läuft violett durch die jeweilige Geometrie, die violette Raute zeigt dieselbe Position im Phasendiagramm, das letzte tatsächliche komplexe Segment wird in der Cornu-Kette betont. Pause, Reset und neue Parameter erhalten die Synchronisation. Grün zeigt den Fermat-Weg, gestrichelt wenn durch das Fenster gesperrt.

## Modell

Optische Weglänge ℓ = n₁L₁+n₂L₂; t = ℓ/c. Fermat-Punkt ist in diesen einfachen Geometrien das einzige Minimum (allgemein: stationärer optischer Weg). Relative Phase Δφ = 2π(ℓ−ℓ_F)/λ₀. Die Cornu-artige Summe verwendet gleich gewichtete Mittelpunkts-Stützstellen, mit fester Norm Δy/(12 cm); kein absolutes Intensitätsmodell. Das Programm warnt bei zu grober Phasenabtastung. Kein vollständiges dreidimensionales Huygens-Fresnel-Integral, keine Fresnel-/Polarisationskoeffizienten; exakt dieselben didaktischen Annahmen wie im freigegebenen Python-Prototyp.

## Tests

`tests/test_HTML.py` mit NumPy, SciPy, Playwright, Chromium und freigegebenem Python-Prototyp ausführen (Nachbarordner 06 oder neben der HTML-Datei als cornu_fermat.py).

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/06_cornu_fermat/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/06_cornu_fermat/cornu_fermat.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/06_cornu_fermat/cornu_fermat.py)
