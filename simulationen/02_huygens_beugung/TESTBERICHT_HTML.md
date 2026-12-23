# IF02 – HTML-Testbericht

**Verbindliche Python-Grundlage:** SHA-256 `134694d8d6cda5592d75b45a4c01cdd39c8875c62994b39bbf475dc83ff841a1`, unverändert. **Geprüfte HTML-Datei:** SHA-256 `976bbee0dd78b943739ef724a0cc85d3167d16a8a87b4bf7ba5c2624e037e8c4`.

**Tatsächlich durchgeführte Modellprüfungen:** 8001 unabhängige SciPy-Hankelwerte (maximal absolut 2,0295 · 10⁻¹², relativ 8,7858 · 10⁻¹²); Gauss-Legendre-Knoten/Gewichte 2,2204 · 10⁻¹⁶ bzw. 1,7804 · 10⁻¹³. 192 adaptive komplexe Einzelspalt-Integrale, maximaler Fehler 6,1787 · 10⁻⁸, direkte Python-Parität 1,1386 · 10⁻¹³. 120 adaptive Doppelspalt-Integrale einschließlich Berührung, maximal 6,1787 · 10⁻⁸, Python-Parität 2,1178 · 10⁻¹³. Unabhängiges Fernfeldminimum bestätigt, tatsächlich gerasterte Feldwerte und Messschnitt mit Python verglichen.

**Tatsächliche Browserprüfung:** 36/36 Prüfgruppen in Chromium/Playwright unter Linux, direkter lokaler Dateiaufruf mit deaktiviertem Netz. Start/Pause, Zeitregler, Tempo, Messschnitt per Klick/Eingabe, drei Sichtbarkeitsoptionen, Presets, Wellenlänge, Schieberegler, ungültige Werte, Einzel-/Doppelspalt, Abstand, Überlappungsablehnung, kohärente Feldsumme, berührende Öffnungen, Begrenzung der Blende, Ende/Neustart/Anfang und vollständige Rücksetzung. Drei Auflösungen 1024 × 768, 1366 × 768 und 1920 × 1080 sowie DPR 2, neun tatsächliche Screenshots; repräsentative Ansichten aller drei Größen visuell kontrolliert. Keine JS-Laufzeitfehler und keine externen Ressourcenabrufe.

**Parität und Abweichungen:** Hankel-Funktion, Gauss-Legendre-Quadratur, Aperturintervalle, komplexe phasenrichtige Feldsumme und Parametergrenzen entsprechen der SciPy-freien Python-Grundlage. Symmetrisches Raster nutzt Spiegelgleichheit als Rechenoptimierung. Canvas ersetzt Matplotlib; Wellenberge aus interpolierten Nulldurchgängen der imaginären Komponente bei positiver reeller Komponente, entspricht der Python-Phasenmarkierung (geringfügig andere Konturinterpolation möglich). Rasterauflösung und feste Farbsättigung gleich; geometrische Halbkreise illustrativ, nicht die berechnete Summe. Browserzeit mittels requestAnimationFrame statt Tk-Timer. Alle Einstellungen, Abschaltungen und die Startwerte erhalten.

**Grenzen/ausstehend:** stationäres skalares 2D-Modell, keine Rückreflexion an der Blende oder Wasser-Hydrodynamik. Zone x<0,18λ bleibt grafisch unaufgelöst. Persönlicher Windows-Unterrichts-PC-Test und andere Browser-Engines stehen aus. Keine offizielle Veröffentlichung.

**Reproduzierbarkeit:** `tests/test_browser.py` mit Playwright, unabhängiger SciPy-Referenz und Python-Referenzdatei (nur zum Test), Chromium optional über `CHROMIUM_PATH`; vollständiger Lauf in `tests/browser-tests.log`.

**Empfohlener nächster Schritt:** Persönliche HTML-Prüfung.
