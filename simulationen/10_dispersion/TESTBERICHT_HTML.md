# IF10 – HTML-Testbericht

Python-SHA-256 (unverändert, freigegeben): 6b39544d41796fe11d6a332c271a5b5f01ae2dfe2b4fd925ff24f4f86baabf8c  
HTML-SHA-256: cbc9afaad1bc1fd414d25772f91dfb43be178668f40023ad9c36fe75ede9d3a3

## Tatsächlich durchgeführt

- 52/52 tatsächliche Offline-Chromium-Prüfungen einschließlich der aggregierten physikalischen Tests.
- 1546/1546 vollständige Python-HTML-Vergleichsfälle: Medienwerte, Snell-Winkel beider Flächen, Austritts-/Reflexionsvektor, Strahl-/Flächenschnittpunkte und gültige Gitterordnungen.
- 1546/1546 unabhängige Vektor-Snell-/Gitterreferenzen: 396 Totalreflexionsfälle, 1302 gültige und 244 ungültige Ordnungen, maximaler Richtungsresidual 2,69·10⁻¹⁵.
- 15/15 besondere Grenz-/Minimumfälle (symmetrischer Minimalweg, exakt streifende Gitterordnung, Übergang zu ungültigem Winkel, normale und konstante Dispersion).
- Bedienung: alle Eingabefelder und Slider, Komma-/Minus-Eingabe und ungültige Werte, Dispersion aus/ein, weiße nullte Ordnung und dispersionsfreier Prismafall, keine erfundenen Strahlen bei ungültiger Ordnung/Totalreflexion, Minimum-Preset, tatsächlicher Mausklick zur Wellenlängenauswahl, Reset.
- 11 Screenshots visuell geprüft: Start, ausgewählte rote Farbe, konstante Brechzahl, nullte Ordnung, Totalreflexion/fehlende Ordnung, 1024×768, 1366×768 mit DPR 1/1,25/1,5/2, 1920×1080; zusätzliche Mobilansicht 390×844 mit bewusst vertikalem Scrollen. Kein Scrollüberlauf am PC, stabiler Live-Resize, keine JS-Ausnahme oder externe Ressource im Offlinebetrieb.

## Modellparität und Grenzen

Keine fachliche Änderung gegenüber dem freigegebenen Python. Responsive SVG statt Tkinter/Matplotlib; sämtliche Programmmodelle, Eingaben, Presets und Darstellungen erhalten. Die Simulation ist statisch-interaktiv (keine zusätzliche Animation erforderlich oder in Python enthalten). Physikalisch korrekte Richtungswinkel, keine künstliche Aufspreizung. Cauchy-Lehrmodell im sichtbaren Bereich, keine Materialdaten, Gruppengeschwindigkeit, Absorption, Fresnel-Leistung oder vollständige Nachverfolgung mehrerer Totalreflexionen. Keine Intensitäts- oder Auflösungsangaben. Spektren nutzen dieselbe Winkelbetragsachse; die Winkelspanne berücksichtigt nur vorhandene Farben.

Windows-/Firefox-/Safari-Praxistest noch ausstehend; reale Chromium-Linux-Prüfung abgeschlossen.

**Empfohlener nächster Schritt:** persönliche Freigabe der eigenständig lauffähigen HTML-Testversion. Keine GitHub-/Portal-/QR-Änderung vorgenommen.
