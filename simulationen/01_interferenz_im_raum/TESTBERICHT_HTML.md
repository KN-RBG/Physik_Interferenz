# IF01 – HTML-Prüfbericht

HTML-SHA-256: e19987345bc0c834c43f61f7af721eec95ef4ed57df184903edc31680d833e42. Referenz: freigegebene Python-Fassung f29310c0e6db90c2726111ff31b023125c01bd45117a8887080b5a4c3f683396.

**99/99 tatsächliche Chromium-Prüfungen** bestanden. Darin enthalten: 1152 punktbezogene Phasor-Vergleiche mit Python (inkl. NaN/Nahbereich), unabhängige Intensitätsformel, 144 Gangunterschied-/Linienbedingungs-Vergleiche, exakte Hyperbelkoordinaten und axiale Degeneration, Farbvorzeichen. Echte Dateiöffnung offline, synchronisierte Eingaben, Validierung/Begrenzung, Slider, tatsächliches Mausziehen, AB-Fixierung, Einzelquelle, Schallmodell, Amplituden- und Linienwechsel, Zeitfortschritt, Start/Pause, Anfang, Reset und d=0/180°. Keine JS-Ausnahme, kein externer Request. 1024×768, 1366×768, 1920×1080 sowie 1366×768 bei DPR2; 12 echte Screenshots visuell geprüft. Der erste Paritätstest markierte die von Playwright als NaN statt null gelieferten Masken fälschlich als Fehler; Testharness korrigiert, gesamte Suite wiederholt. Achsenformatierung verbessert, erneut geprüft.

Prüfprogramme und Belege: tests/test_HTML.py, tests/HTML_tests.log, tests/HTML_checks.json, tests/HTML01_*.png. Browser-Canvas statt Matplotlib, kein Modellunterschied festgestellt; nicht durchgeführt: realer Windows-PC oder andere Browserengines.

Empfohlener nächster Schritt: persönliche HTML-Prüfung.
