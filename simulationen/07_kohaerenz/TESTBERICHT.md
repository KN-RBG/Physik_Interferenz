# IF07 – Testbericht Python (überarbeitete Animation)

## Tatsächlich durchgeführt

- **135 unabhängige Modellprüfungen** bestanden: bisherige 92 Prüfungen mit vier Parameterkombinationen (einschließlich Grenzwerte), Punktquelle, erste und weitere Nullstellen, Vorzeichenwechsel der sinc-Funktion, numerische Intensitätsintegration über 12001 unabhängige Quellpunkte, Intensitätsgrenzen, Intervallschnitt sowie gemessene Sichtbarkeit aus Intensitätsextrema. Zusätzlich 43 Prüfungen der aktiven Quellpunktfolge, des Punktquellen-Grenzfalls, der Phase und Intensität am markierten Schirmpunkt P sowie des laufenden Abtastpunkts in den Wellenzug-Intervallen.
- **47 echte Tk-Interaktions- und Layoutprüfungen** bestanden: Zahleneingaben mit Komma, Schieberegler, ungültige Eingabe (NaN), Moduswechsel, sämtliche Presets, Start/Pause, Anfang, stabiler Pausenzustand, Tempo, vollständiges Reset mit Scan-Checkbox, laufende aktive Quellpunkte und synchroner Abtastcursor bei festem einstellbarem Parameter, weiterhin Parameterwachstum im Scan, keine Tk-Ausnahmen. Test des normalen Starts `python kohaerenz.py`: Anwendung blieb über fünf Sekunden geöffnet, kein Startfehler.
- **8 echte Screenshots**: beide Modi auf 1000 × 690, 1326 × 722 und 1600 × 900 Fensterpixeln; zusätzlich aktive Quelle M mit laufenden Pfadmarkern und zeitlicher Abtastpunkt im Überlappungsbereich. Sämtliche Bilder einzeln visuell überprüft, keine abgeschnittenen Bedienelemente oder Diagrammtitel in den finalen Bildern.
- Beim ersten Regressionsdurchlauf der dauerhaften Animation wurde eine zu dicht getaktete Tk-Idle-Zeichenschleife festgestellt: Die nächste Animation wird nun erst nach Abschluss der ausstehenden Zeichnungen geplant. Wiederholung des gesamten Modell-, GUI- und Direktstarttests erfolgreich.

## Theoretisch überprüft

Paraxiale Geometrie, kontinuierliches Intensitätsmittel statt inkohärenter Feldsummation, Grenzwerte und invertierte Streifen bei negativem Kohärenzgrad. Pfadmarker verdeutlichen den Beitrag der aktivierten Quelle; sie sind keine maßstäbliche Lichtlaufzeit. Der angezeigte Phasenunterschied am zentralen P entspricht exakt der aktuellen Beispielquelle, ohne Beeinflussung der analytischen Mittelung. Rechteck-Hüllkurvenmodell mit optischer Trägerperioden-Mittelung, Sichtbarkeit gleich relativer Überlappungsdauer; roter Abtastcursor zeigt vorhandene Trägerwerte in beiden Diagrammen synchron. Keine Beugungshülle, kein spektrales Materialmodell; didaktische Grenzen sind in README und Oberfläche kenntlich gemacht.

## Nicht geprüft / offen

Native Windows-Darstellung, Betrieb auf dem konkreten Schul-PC sowie persönliche didaktische Prüfung. Linux-Tk im virtuellen X-Server (echtes Fenster, echte Ereignisse und Screenshots), kein nativer Browser- oder HTML-Test in dieser Phase. Kein GitHub-Deployment oder Portal geändert. Kein Vergleich mit realen Messdaten; Modelle sind idealisiert.

**Nächster Schritt:** Persönliche Prüfung und Freigabe des überarbeiteten Python-Prototyps als Voraussetzung der HTML-Umsetzung.
