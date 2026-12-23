# IF07 – Testbericht Python

## Tatsächlich durchgeführt

- **92 unabhängige Modellprüfungen**: vier Parameterkombinationen (einschließlich Grenzwerte), Punktquelle, erste und weitere Nullstellen, Vorzeichenwechsel der sinc-Funktion, numerische Intensitätsintegration über 12001 unabhängige Quellpunkte, Intensitätsgrenzen. Zeitliche Kohärenz mit drei Kohärenzlängen und sechs Gangunterschieden je Länge: Referenz aus Intervallschnitt sowie gemessene Sichtbarkeit aus numerischen Intensitätsextrema.
- **37 echte Tk-Interaktions- und Layoutprüfungen**: Start der normalen Tk-Anwendungsklasse (nicht Mock), Zahleneingaben mit Komma, Schieberegler, ungültige Eingabe (NaN), Moduswechsel, sämtliche Presets, Start/Pause, Anfang, stabiler Pausenzustand, Tempo, vollständiges Reset, keine Tk-Ausnahmen; Screenshots beider Modi bei 1000 × 690, 1326 × 722 und 1600 × 900 Fensterpixeln.
- Wiederholte Sichtkontrolle der gerenderten GUI. Zunächst verdeckter Auswertungsblock und abgeschnittener Resetknopf bei kompaktem Fenster; behoben durch kompakte Grenzfall- und Scan-Zeilen, zusammengefasste Intensitätswerte und Verlagerung der Erklärung in die Kopfzeile. Ergänzung der zuvor nur farblich erkennbaren A/M/B-Punkte im Schaltbild. Betroffene Modell- und GUI-Tests vollständig wiederholt.

## Theoretisch überprüft

Paraxiale Geometrie, kontinuierliches Intensitätsmittel statt inkohärenter Feldsummation, Grenzwerte und invertierte Streifen bei negativem Kohärenzgrad. Rechteck-Hüllkurvenmodell mit optischer Trägerperioden-Mittelung, Sichtbarkeit gleich relativer Überlappungsdauer, sinnvolle Gangunterschiede und SI-basiert umgerechnete Einheiten. Keine Beugungshülle, kein spektrales Materialmodell; didaktische Grenzen sind in README und Oberfläche kenntlich gemacht.

## Nicht geprüft / offen

Native Windows-Darstellung, Betrieb auf dem konkreten Schul-PC sowie persönliche didaktische Prüfung. Linux-Tk im virtuellen X-Server (echtes Fenster, echte Ereignisse und Screenshots), kein nativer Browser- oder HTML-Test in dieser Phase. Kein GitHub-Deployment oder Portal geändert. Kein Vergleich mit realen Messdaten; Modelle sind idealisiert.

**Nächster Schritt:** Persönliche Prüfung und Freigabe des Python-Prototyps als Voraussetzung der HTML-Umsetzung.
