# IF07 – HTML-Testbericht

**237/237 Prüfungen in tatsächlichem Chromium offline bestanden.** Getestet wurde der lokale normale Einstieg über file://, die bytegenau freigegebene Python-Referenz verifiziert. Python-Parität bei 24 räumlichen Parameterfällen (je 27 Schirmwerte, vorzeichenbehafteter Kohärenzgrad), numerische unabhängige Intensitätsintegration über jeweils 12001 Quellpunkte, 18 zeitlichen Fällen mit je 10001 Phasenwerten und unabhängigem Intervallschnitt/Extremwertkontrast, 36 Quellpunkt-/Phasenfällen und 72 Wellenzug-Abtastfällen. Punktquelle, erste Nullstelle, Nebenmaxima, exakt überlappende/getrennte Wellenzüge geprüft.

Reale Browserinteraktionen: beide Modi, alle Zahleneingaben mit Dezimalkomma, Slider per Tastatur, ungültige Eingabe, Presets, Start/Pause, Anfang, Tempo, vollständiges Reset, Scan mit und ohne Parameteränderung, aktive Pfade und synchroner Abtastcursor. Bei Nullstelle V=0 bleibt I/I_m=1; speziell Prüfung der gezeichneten Mittelwertlinie und des homogenen Schirmstreifens. Die zuerst erkannte künstliche Streifung durch SVG-Teilflächen wurde durch einen kontinuierlichen SVG-Farbgradienten ersetzt; der Volltest wurde erneut erfolgreich ausgeführt.

15 Screenshots: beide Modi bei CSS 1024×768, 1366×768 und 1920×1080 sowie jeweils 1366×768 bei DPR 1,25/1,5/2, plus Nullstelle/aktiver Pfad/Abtastung. Visuell überprüft, keine abgeschnittenen Steuerungen. Keine externen Netzwerkrequests, keine Browser-Ausnahmen. Browsergrafik über SVG statt Matplotlib, keine fachlichen Funktionsabweichungen festgestellt.

Noch nicht untersucht: persönlicher Unterrichtstest auf dem nativen Windows-Schul-PC, Firefox/Safari, reale Messdaten. Keine Veröffentlichung, kein Portal/Routing/QR geändert.

**Nächster Schritt:** Persönliche HTML-Prüfung.
