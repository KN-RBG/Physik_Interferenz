# IF14 – Doppelspalt: Einfluss des Einzelspalts (HTML-Version)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Einzeldatei simulation.html direkt lokal im Browser öffnen; keine externen Bibliotheken oder Netzverbindungen. Funktionsgetreuer Nachbau der persönlich freigegebenen Python-Datei: animierte Spaltbreite oder Spaltmittenabstand mit Original-Voreinstellungen, Start/Pause/Fortsetzen und Tempo, Direkteingaben/Slider für Breite, Abstand, Schirmabstand, Wellenlänge und symmetrischen Schirmausschnitt. Maßstäbliche Blendenöffnung, fünf Intensitätskurven und Einzelspaltminima, exakte/nahe fehlende Ordnungen, Kennzahlen und synchrones Schirmbild. Vollständiger Reset. 

Unveränderte fachliche Grundlage: exakte Winkelgeometrie (Fernfeld), I₁/I₀ = I₂/I₀ = Ienv/4, inkohärente Summe Ienv/2, kohärente Einhüllende Ienv und Gesamtintensität Ienv cos²φ; einheitlicher Bezug I₀ ist die Intensität beider kohärent offenen Spalte bei x=0. Exakte gemeinsame Nullstellen und die nur nahe unterdrückten Ordnungen werden getrennt markiert. Normierung und adaptive Abtastung sind gleich der freigegebenen Python-Version. Schirmfarbe und Helligkeit sind schematisch; keine absolute Intensitätsmessung und kein Nahfeldmodell.

## Browserbedingte Abweichungen

Responsive SVG/Canvas statt Matplotlib. Standbild als PNG direkt im Browser; animierter Export als WebM und zusätzlich MP4, sofern der Browser MediaRecorder für dieses Format unterstützt. Der Export berechnet dieselben 160 Schleifen-Phasen wie Python und gibt ein 1000×680-Video mit Diagrammen, Kennzahlen und Legende aus. Abhängig von Renderinggeschwindigkeit und Browsercodierung können Videoframerate und Dauer vom festen Python-Export abweichen; der Nutzerzustand (einschließlich laufender/pausierter Animation) wird nach dem Export wiederhergestellt. GIF wird nicht im Browser erzeugt (der Python-CLI-GIF-/MP4-Export bleibt verfügbar). PNG ist unabhängig vom Videoformat.

Offizielle Veröffentlichung am 23.12.2026.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/14_doppelspalt_einhuellende/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/14_doppelspalt_einhuellende/doppelspalt_einhuellende.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/14_doppelspalt_einhuellende/doppelspalt_einhuellende.py)
