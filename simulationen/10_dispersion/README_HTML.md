# IF10 – Dispersion am Prisma im Vergleich zum Gitter – HTML-Version (JG1/JG2)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Datei `simulation.html` lokal speichern und in einem modernen Browser öffnen. Alles ist in dieser einen Datei enthalten; kein Netzwerkzugriff für die eigentliche Simulation. Der Portal-Link benötigt nur beim Anklicken eine Verbindung.

## Bedienung

- Wähle die Vakuumwellenlänge über Slider, Direkteingabe oder einen Klick im Winkeldiagramm. Der dazugehörige Strahl, Medienmesswerte und Winkel sind hervorgehoben.
- Prismenwinkel, Einfallswinkel, Brechzahl bei 550 nm und Dispersion B variieren. Ohne Dispersion lenkt das Prisma weiterhin ab, zerlegt aber das weiße Licht nicht. „Prisma: Minimum (550 nm)“ stellt den symmetrischen Weg bei dieser Farbe ein, soweit der Einfallswinkelbereich ausreicht.
- Gitterkonstante und ganzzahlige vorzeichenbehaftete Ordnung einstellen. Gegenordnung gestrichelt, nullte Ordnung unzerlegt. Ungültige Ordnungen werden nicht gezeichnet.
- Winkelkurven und Spektralfarben auf gemeinsamer Winkelbetragsachse vergleichen. Normal dispersives Prisma: blau stärker; Gitter bei vorhandener Ordnung: rot stärker. „Startwerte“ stellt alle Werte zurück.

## Fachliches Modell

Cauchy-Lehrmodell n(λ₀)=n₅₅₀ + B[(λ₀ in µm)⁻²−(0,55 µm)⁻²]. Keine Behauptung, reale Materialdaten abzubilden. Im Glas (Phasengeschwindigkeit) c=c₀/n, λ=λ₀/n, f=c₀/λ₀ unverändert. Luftindex 1.

Exakte Snell-Brechung an Eintritts- und Austrittsfläche: r₁=arcsin(sin i/n), r₂=A−r₁, e=arcsin(n sin r₂), δ=i+e−A. Bei Totalreflexion wird der intern reflektierte Weg zum nächsten Rand korrekt verfolgt, **kein** ausgehender Strahl erfunden. Weitere Reflexions-/Austrittsversuche sind nicht Teil des Modells. Gitter: sin θ=mλ₀/g, nur |mλ₀/g|≤1. Die Winkel sind physikalisch korrekt, keine künstliche Vergrößerung der Auffächerung. Farben sind schematisch; keine Intensitäts- oder Auflösungsdarstellung.

## Tests

`tests/test_HTML.py` mit NumPy, Playwright, Chromium und freigegebenem Python-Prototyp ausführen (Nachbarordner 10 oder als dispersion.py neben HTML).

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/10_dispersion/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/10_dispersion/dispersion.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/10_dispersion/dispersion.py)
