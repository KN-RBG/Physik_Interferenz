# IF01 – HTML-Prüfbericht

HTML-SHA-256: 4700f5b811e3eb44fb28b05444138a72659e6a2e88b7c84a40698e439bf2d866. Referenz: freigegebene Python-Fassung f29310c0e6db90c2726111ff31b023125c01bd45117a8887080b5a4c3f683396.

**99/99 tatsächliche Chromium-Prüfungen** bestanden. Darin enthalten: 1152 punktbezogene Phasor-Vergleiche mit Python (inkl. NaN/Nahbereich), unabhängige Intensitätsformel, 144 Gangunterschied-/Linienbedingungs-Vergleiche, exakte Hyperbelkoordinaten und axiale Degeneration, Farbvorzeichen. Echte Dateiöffnung offline, synchronisierte Eingaben, Validierung/Begrenzung, Slider, tatsächliches Mausziehen, AB-Fixierung, Einzelquelle, Schallmodell, Amplituden- und Linienwechsel, Zeitfortschritt, Start/Pause, Anfang, Reset und d=0/180°. Keine JS-Ausnahme, kein externer Request. 1024×768, 1366×768, 1920×1080 sowie 1366×768 bei DPR2; 12 echte Screenshots visuell geprüft. Der erste Paritätstest markierte die von Playwright als NaN statt null gelieferten Masken fälschlich als Fehler; Testharness korrigiert, gesamte Suite wiederholt. Achsenformatierung verbessert, erneut geprüft. Nach erster Testfassung die Hover-Farbe des Primärbuttons kontrastreich korrigiert, gesamte Suite erneut 99/99 bestanden. Zusätzlich 4/4 tatsächliche Hoverprüfungen (CSS-Farbe weiß auf Dunkelblau) und 4 Screenshots visuell gesichtet. Insgesamt 103/103 Prüfgruppen und 16 echte Screenshots.

Prüfprogramme und Belege: tests/test_HTML.py, tests/HTML_tests.log, tests/HTML_checks.json, tests/test_HTML_hover.py, tests/HTML_hover.log, tests/HTML01_*.png. Browser-Canvas statt Matplotlib, kein Modellunterschied festgestellt; nicht durchgeführt: realer Windows-PC oder andere Browserengines.

Empfohlener nächster Schritt: persönliche HTML-Prüfung.
