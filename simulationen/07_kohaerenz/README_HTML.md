# IF07 – Räumliche und zeitliche Kohärenz des Lichts (HTML-Version)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Einzelne Datei `simulation.html` lokal im modernen Browser öffnen. Keine Serverinstallation, kein Internet, keine externen Bibliotheken. Der Port basiert bytegenau auf `kohaerenz.py`, SHA-256 390319bbca9ef6c998c99d17b0b3d766f90b07d06ae163e81d570f0e1d40cbf7.

Beide Modi, alle Parameterbereiche/Startwerte und Presets entsprechen Python: räumliche Kohärenz am Doppelspalt mit analytischer Integration über eine kontinuierliche inkohärente Quelle, Einzelfransen A/M/B, aktueller hervorgehobener Quellpunkt mit beiden schematischen Wegen, Phase am Schirmpunkt P, Intensitätskurve und Sichtbarkeit; zeitliche Kohärenz mit zwei rechteckigen Wellenzügen, synchroner roter Abtastung, Überlappungsbereich, Phasen-Intensitätsbild und Sichtbarkeitskurve. Die erste räumliche Nullstelle lässt den normierten Mittelwert 1 unverändert; der Schirmstreifen ist homogen grau. Die Scan-Checkbox steuert, ob Breite oder Gangunterschied automatisch mitgeführt werden. Start/Pause, Anfang, Startwerte und Tempo wie in Python; Steuerung per Regler und direkter Zahleneingabe. Schematische Marker nicht als maßstäbliche Lichtlaufzeit interpretieren.

Modellgrenzen: paraxiale Geometrie, gleichmäßig heller inkohärenter Beleuchtungsspalt, keine Einzelspalt-Einhüllende, rechteckige Hüllkurve und Trägerperioden-Mittelung, keine empirische Spektrallinie. Abweichungen: HTML-typische SVG-Darstellung, gleichmäßiger Farbgradient im Schirmbild statt Matplotlib-Raster; Achsenraster/Ausrichtung und Browser-Skalierung geringfügig anders, kein Modell-/Funktionsunterschied festgestellt. Der Rücklink zum Portal ist lediglich Navigation, für die lokale Ausführung nicht erforderlich.

Tests: `python tests/test_HTML.py` mit NumPy, Playwright und Chromium; `CHROMIUM_PATH` auf lokale Chromium-Datei setzen. Python-Referenz wird aus dem benachbarten Verzeichnis 07 geladen.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/07_kohaerenz/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/07_kohaerenz/kohaerenz.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/07_kohaerenz/kohaerenz.py)
