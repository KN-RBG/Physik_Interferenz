# 10 – Dispersion am Prisma im Vergleich zum Gitter (JG1/JG2)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `dispersion.py` mit Python 3 starten. Benötigt NumPy, Matplotlib, Pillow und Tkinter. Keine Netzwerkverbindung oder weiteren Projektdateien nötig.

## Unterrichtsbezug und Bedienung

Skript Abschnitt 7.13 (S. 7-35): Lichtgeschwindigkeit, Brechungsindex, normale Dispersion und Vergleich von Prisma und Gitter.

- Wähle eine Vakuumwellenlänge zwischen 380 und 750 nm. Der zugehörige Strahl und die Winkelwerte sind hervorgehoben. Die Wellenlänge kann auch im unteren linken Diagramm angeklickt werden.
- Verändere Prismenwinkel, Einfallswinkel, Brechzahl bei 550 nm und Dispersion B. Der Prismaweg ist maßstäblich in den Winkeln; die kleine physikalische Auffächerung wird nicht künstlich verstärkt.
- Schalte die Dispersion aus (oder B auf null): Das Prisma lenkt weiterhin ab, zerlegt aber das weiße Licht nicht. Der Gittereffekt bleibt erhalten.
- „Prisma: Minimum (550 nm)“ stellt den symmetrischen Strahlengang für 550 nm her, sofern er im zulässigen Einfallswinkelbereich liegt.
- Verändere die Gitterkonstante und die vorzeichenbehaftete ganzzahlige Ordnung. Gezeichnet werden gewählte und gestrichelt gespiegelte Gegenordnung sowie die unzerlegte nullte Ordnung. Fehlende Ordnungswinkel werden nicht erfunden.
- Vergleiche die Ablenkwinkel über der Wellenlänge sowie die Spektralfarben auf gemeinsamer Winkelbetragsachse. Normal dispersives Prisma: kürzere Wellenlängen stärker abgelenkt; Gitter bei vorhandener Ordnung: längere stärker.
- Separate Messwerte zeigen n, Wellenlänge und Phasengeschwindigkeit im Glas sowie die unveränderte Frequenz. Die Winkelwerte beziehen sich auf die ausgewählte Farbe. Alle Regler haben Direkteingaben; „Startwerte“ setzt den Versuch zurück.

## Fachliches Modell

Normale modellhafte Cauchy-Dispersion:

n(λ₀) = n₅₅₀ + B[(λ₀ in µm)⁻² − (0,55 µm)⁻²].

Standard: n₅₅₀ = 1,52; B = 0,012 µm². Keine Zuordnung zu einem tatsächlichen optischen Glas. Luftindex 1. Im Medium gilt c = c₀/n, λ = λ₀/n, f = c₀/λ₀ unverändert. c ist die Phasengeschwindigkeit; Gruppengeschwindigkeit ist nicht modelliert.

Prisma: einfallender Strahl trifft senkrechte Eintrittsfläche bezüglich ihrer lokalen Normalen unter Winkel i. r₁ = arcsin(sin i/n), r₂ = A−r₁, e = arcsin(n sin r₂), δ = i+e−A. Bei |n sin r₂|>1 kommt es beim ersten Austrittsversuch zur Totalreflexion. Die intern reflektierte Richtung wird vektoriell berechnet und bis zur nächsten Grenze gezeichnet; weitere Auftreff-/Austrittsversuche sind nicht Teil dieses Lehrmodells.

Gitter: senkrechter Einfall, sin θ = mλ₀/g; nur |mλ₀/g|≤1 liefert einen reellen Winkel, einschließlich streifender Grenzrichtung. Negative Ordnungen sind gespiegelt. Die nullte Ordnung bleibt für weißes Eingangslicht unzerlegt. Die Balken im Spektrum sind illustrative Farbsymbole, **keine Intensitäts- oder Auflösungsdarstellung**. Die Winkelspanne bezieht sich nur auf vorhandene Austrittsfarben bzw. Ordnungen.

## Reproduktion der Prüfungen

```bash
python dispersion.py --test
python tests/test_reference.py
```

Die beiden Shellprogramme der GUI-/Startprüfung nutzen Xvfb und xauth in der Linux-Testumgebung. Die eigentliche Python-Datei läuft unabhängig davon. Siehe TESTBERICHT.md.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/10_dispersion/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/10_dispersion/dispersion.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/10_dispersion/dispersion.py)
