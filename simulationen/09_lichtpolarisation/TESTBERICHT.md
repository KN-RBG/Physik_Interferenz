# IF09 – Testbericht Python

## Tatsächlich durchgeführt

- **247 unabhängige Modellprüfungen** bestanden. Prüfung der ersten Folie bei wechselnden Winkeln; für 80 Winkelkombinationen der drei Folien unabhängige 2×2-Jones-Kohärenzmatrix aus unpolarisiertem Licht und Prüfung der monotonen Intensitätsabnahme. Grenzfälle parallel, gekreuzt, Zwischenfolie bei 45°. Neun Kombinationen aus Konzentration und Weglänge, je vier Analysatorstellungen mit unabhängiger Vektorprojektion; Mauswinkel-Inversion; signierte Feldprojektion und Intensitätsquadrat der Feldamplituden bei optischer Drehung.
- **45 echte GUI-Interaktions- und Layoutprüfungen** mit Tkinter/Matplotlib: 1/2/3 Folien, alle drei Folien per echten Mausdruck-/Drag-/Loslass-Ereignissen, synchronisierte Regler und Eingaben inklusive Dezimalkomma und Abweisung von NaN, Beispiele, Start/Pause/Anfang und Tempo, stabile Pause, Zuckermodus inkl. Maus auf Polarisator/Analysator, Weglänge und Konzentration, automatische Dunkelstellung und daraus bestimmte Konzentration, Lösung entfernen, vollständiges Reset, keine Tk-Callback-Ausnahmen.
- **9 echte, einzeln visuell betrachtete Screenshots**: je beide Modi auf 1000 × 690, 1326 × 722 und 1600 × 900 Fensterpixeln; zusätzlich Einzelfolie mit 50 %, gekreuzte Folien mit 0 % und Zuckerlösung in Dunkelstellung mit Konzentrationsausgabe. Frühere kleine Überlappungen der Elemente-Beschriftung und zu lange Diagrammüberschrift bei kleinstem Fenster korrigiert, Folien visuell von Drahtgittern abgegrenzt, kontinuierliche Drehung in der Küvette und signierte Vektorprojektionen ergänzt, alle Tests erneut durchlaufen.

## Theoretisch überprüft

Malus-Gesetz, konstantes 1/2 hinter erster idealer Folie bei unpolarisiertem Licht, 1/8 bei 45°-Zwischenfolie zwischen gekreuzten Folien, Energieabnahme infolge Absorption (keine Reflexion), maximale Drehung unter 90° und eindeutige Konzentrationsbestimmung im begrenzten Modellbereich, physikalische Einheiten und NIST-Richtwert für Saccharose. Symbolische räumliche Darstellung (keine maßstäbliche Wellenlänge, repräsentatives Ensemble vor dem ersten Filter), idealisierte lineare Polarisation, konstantes Materialverhalten. Keine Verwechslung mit Oechsle-Dichte.

## Noch nicht durchgeführt

Native Windows-Darstellung und persönliche didaktische Prüfung auf dem Schul-PC; Linux-Tk mit virtuellem X-Server getestet, keine Mock-UI. Kein Vergleich mit konkreten experimentellen Messdaten, keine echte Farb-, Filterverlust- oder Konzentrationsabhängigkeitskalibrierung. HTML und Veröffentlichung nicht Teil dieses Auftrags.

**Nächster Schritt:** Persönliche Prüfung und Python-Freigabe als Voraussetzung der HTML-Umsetzung.
