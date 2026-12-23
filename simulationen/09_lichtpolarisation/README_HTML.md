# IF09 – Polarisation des Lichts (HTML-Version)

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Einzelne Datei `simulation.html` lokal im modernen Browser öffnen. Keine Serverinstallation, kein Internet, keine externen Bibliotheken. Port der bytegleich freigegebenen Python-Datei `lichtpolarisation.py`, SHA-256 619b5487ed23c7486312636d793dd1ceba4f935cad36b33fba4a349813427fbd.

Die zwei Modi und Parameterbereiche entsprechen Python: ideal absorbierende Polarisationsfolien (1/2/3 auswählbar), relative Intensität hinter der ersten Folie unabhängig vom Winkel 50 %, gekreuzt 0 %, mit 45°-Zwischenfolie 12,5 %; normierte, signierte Feldschwingungen, Schirmhelligkeit, gesamte Intensitätskette, Absorption und Malus-Kurve. Zweiter Modus: verlustfreie optische Drehung in Saccharose, deklarierte Weglänge in dm, Konzentration in g/mL, Dunkelstellung manuell oder per Preset, Abweichung und daraus ermittelte Konzentration. Alle Folien lassen sich in der perspektivisch schrägen Ansicht direkt per Maus drehen (markierte Durchlassachse greifen) oder über synchronisierte Regler und Eingaben einstellen. Positive Winkel von +y nach +z, modulo 180°. Zeitlupe Start/Pause, Anfang, Startwerte, Tempo.

Physikalische Gleichungen, Parameter und Grenzen wie im Python-README. Gerundete spezifische Drehung 66,5 °·mL/(dm·g) für Natrium-D-Licht bei 20 °C, Quelle NIST SP 260-217 (https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.260-217.pdf#page=36); nicht mit Oechsle-Dichte verwechseln. Reale Absorptions-/Streuverluste und Dispersion nicht modelliert. Die orange Linien am Eingang symbolisieren repräsentative momentane Richtungen unpolarisierten Lichts, keine gleichzeitig kohärente Feldsumme; Geometrie und Wellenlänge schematisch. Hinter der ersten Folie gilt das Malus-Gesetz; signierte Feldamplituden werden durch Projektion weitergegeben, in der Küvette verlustfrei kontinuierlich rotiert.

Abweichungen: SVG statt Matplotlib, etwas andere Browser-Skalierung und Beschriftungs-/Achsenanordnung. Keine fachphysikalischen oder funktionalen Abweichungen festgestellt. Der Rücklink zum Portal ist lediglich Navigation, zum lokalen Ausführen nicht erforderlich.

Tests: `python tests/test_HTML.py` mit NumPy, Playwright und Chromium; `CHROMIUM_PATH` auf lokale Chromium-Datei setzen. Python-Referenz wird aus dem benachbarten Verzeichnis 09 geladen.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/09_lichtpolarisation/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/09_lichtpolarisation/lichtpolarisation.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/09_lichtpolarisation/lichtpolarisation.py)
