# 06 – Wellenoptik, Fermat und Cornu-Spirale (JG1/JG2)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `cornu_fermat.py` lokal mit Python 3 starten. Benötigt NumPy, Matplotlib, Pillow und Tkinter. Keine Netzwerkverbindung oder weiteren Projektdateien erforderlich.

## Unterrichtsbezug

Skript Abschnitt 7.9 (S. 7-26 bis 7-30): Übergang von Wellenoptik zu Strahlenoptik, direkter Weg durch ein Fenster, Reflexion und Brechung nach Fermat und Cornu.

- Im Modus direkter Weg liegen Quelle und Ziel auf gegenüberliegenden Seiten des Fensters. Beide Ortskoordinaten sind veränderbar. In Reflexion liegen beide auf der gleichen Seite; der goldene Bereich ist das betrachtete reflektierende Teilstück. Bei Brechung sind die beiden Brechzahlen einstellbar. Das Fenster begrenzt den betrachteten Grenzflächenbereich.
- Die goldene Öffnung bzw. aktive Fläche wird über Mitte und Breite verändert. Ein Klick in Grenzflächennähe im Ortsdiagramm verschiebt ebenfalls die Mitte. „Fenster um Fermat-Punkt zentrieren“ richtet die Öffnung auf den stationären optischen Weg aus.
- Der grüne Weg ist das mathematische Fermat-Minimum. Ist der Punkt außerhalb der Öffnung, wird der Weg gestrichelt als gesperrt gezeichnet. Nur tatsächlich betrachtete Stützstellen tragen zur Zeigersumme bei.
- Das Laufzeit-/Phasendiagramm zeigt die Örtlichkeit des Minimums und die Laufzeitdifferenz in ps auf der rechten Skala. Die Cornu-artige Kurve ist die kumulative komplexe Summe aller diskreten Zeiger im betrachteten Bereich; die rote Resultierende zeigt die normierte Amplitude.
- „Aufbauen“ entwickelt die Zeigerkette schrittweise. Der gerade zuletzt hinzuaddierte Weg läuft in Violett durch die jeweilige Geometrie, der zugehörige Punkt ist mit einer violetten Raute im Weg- und Phasendiagramm markiert und der letzte tatsächliche Zeiger in der Cornu-Kette betont. Der Stützstellenwert y_i wird angezeigt. Bei 0 % gibt es noch keinen aktuellen Weg; bei 100 % bleibt der letzte Weg markiert. Pause, Teilaufbau, Parameterwechsel und Reset aktualisieren alle drei Bilder gemeinsam.  „Vollständig“ zeigt die Kette vollständig, „Startwerte“ stellt den Versuch zurück. Der Aufbau kann auch per Prozent-Schieberegler oder Direkteingabe eingestellt werden.
- λ₀ ist die Vakuumwellenlänge in einem bewusst maßstäblich reduzierten Lehrmodell. Die Breite und Stützstellenzahl erlauben eine sichtbar gewundene Cornu-artige Kurve. Bei zu grober Phasenabtastung warnt die Simulation.

## Modell

Für einen Weg über die Grenzfläche bei y:
L₁ = √(a² + (y−y_Q)²), L₂ = √(b² + (y−y_Z)²), ℓ = n₁L₁+n₂L₂. Laufzeit t = ℓ/c (Umrechnung cm in m). Fermat-Punkt analytisch bei gleichen Medien, bei Brechung mit monotonem Nullstellensuchverfahren; das einfache geometrische Modell besitzt jeweils ein Minimum.

Relative Phase Δφ = 2π(ℓ−ℓ_F)/λ₀. Die konstante gemeinsame Phase wird weggelassen; sie ändert den Betrag der Zeigersumme nicht. Die Differenz der Wurzellängen wird rationalisiert, um Auslöschung nahe dem Fermat-Minimum zu vermeiden.

Gleich gewichtete Mittelpunkts-Stützstellen, Gewicht Δy/(12 cm); feste Referenzbreite 12 cm. Dadurch wird die Summe nicht bei jeder Breitenänderung neu skaliert und ihre Änderung bleibt interpretierbar. Der normierte Betrag und dessen Quadrat sind **keine absolute physikalische Amplitude bzw. Intensität**. Geometrische Ausbreitung, obliquity-Faktor, Fresnel-Koeffizienten, Polarisation und zusätzliche Randbedingungen sind absichtlich nicht enthalten. Die exakte optische Weglänge statt Parabelnäherung ergibt eine Cornu-artige Kurve, nicht notwendigerweise die mathematisch ideale Euler-Spirale.

## Prüfung und Reproduktion

```bash
python cornu_fermat.py --test
python tests/test_reference.py
```

Der unabhängige Referenztest benötigt zusätzlich SciPy. Die bereitgestellten Linux-Shellprogramme der Tests verwenden die Cloud-Werkzeuge Xvfb und xauth; die eigentliche Simulation läuft eigenständig. Der Testbericht enthält Ergebnisse, Screenshots und Grenzen.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/06_cornu_fermat/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/06_cornu_fermat/cornu_fermat.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/06_cornu_fermat/cornu_fermat.py)
