# IF06 – HTML-Testbericht

Python-SHA-256 (unverändert, freigegeben): 49b347ac7c7c917ab37fc1e5f961aee5e5dbacb33800abc255033d4df8fbcda3  
HTML-SHA-256: 7403a5b39d24263c79c9a55766b6cd261c00f7077b4a4377fe446ac247046c90

## Tatsächlich durchgeführt

- 61/61 tatsächliche Offline-Chromium-Prüfungen einschließlich aller aggregierten physikalischen Tests.
- 380/380 vollständige Python-HTML-Vergleichsfälle (Fermat-Punkt, Δℓ, Phasen, alle kumulativen komplexen Summen, Phasenschrittgrenze): maximale absolute Abweichung komplexe normierte Summe 6,25·10⁻¹⁵.
- 380/380 unabhängige Brent-/Pythagoras-/Snell-/komplexe Summenreferenzen.
- 12/12 unabhängige adaptive Kontinuumsintegrationsfälle, maximaler normierter Fehler 1,91·10⁻⁵ bei 1001 Stützstellen.
- Bedienung: alle Eingabefelder und Slider, drei Geometrien, Brechzahlen, alle Aufbauvarianten, tatsächliches Start/Pause, Markierungen Weg/Phase/Cornu mit identischem Index (auch Rundung bei Halbwerten), gesperrter Fermat-Punkt, Klick auf Grenzfläche, Zentrierung, Reset, Warnung bei zu grober Abtastung.
- 11 Screenshots visuell geprüft: Standardansicht, drei Teilaufbauten, gesperrter Weg; 1024×768, 1366×768 mit DPR 1/1,25/1,5/2, 1920×1080; zusätzliche Mobilansicht 390×844 mit bewusst vertikalem Scrollen. Kein Scrollüberlauf am PC, stabiler Live-Resize, keine JS-Ausnahme oder externe Ressource im Offlinebetrieb.

## Modellparität und Grenzen

Keine inhaltliche Änderung gegenüber dem freigegebenen Python. Responsive SVG statt Tkinter/Matplotlib; gleiche Weglängen, normalisierte Zeigergewichte, Aufbaulogik, drei Geometrien und exakte Synchronisation. Die gestrichelte Fermat-Geometrie ist nicht Bestandteil der Summe, wenn das Fenster den Weg sperrt. Die Phase relativ zum stationären Weg liefert dieselben Beträge; Farben und Skalierung sind didaktisch. Keine absolute Helligkeits- oder Leistungsangabe. Windows-/Firefox-/Safari-Praxistest noch ausstehend; reale Chromium-Linux-Prüfung abgeschlossen.

**Empfohlener nächster Schritt:** persönliche Freigabe der eigenständig lauffähigen HTML-Testversion. Keine GitHub-/Portal-/QR-Änderung vorgenommen.
