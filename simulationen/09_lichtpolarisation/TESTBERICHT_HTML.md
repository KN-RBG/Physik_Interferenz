# IF09 – HTML-Testbericht

**837/837 Prüfungen im tatsächlichen Chromium offline bestanden.** Bytegleich freigegebene Python-Referenz geprüft; lokaler Einstieg direkt über file://. Python-Parität bei 240 Kombinationen aus 1/2/3 Folien und vier Polarisator-, fünf Zwischenfolien- und vier Analysatorwinkeln, jeweils Intensitätskette, unabhängige Jones-Kohärenzmatrix/Absorptionsmonotonie und signierte Feldamplituden. 27 Zuckerlösungsfälle mit drei Weglängen, drei Konzentrationen, drei Analysatorwinkeln, jeweils Python-Parität und unabhängige Vektorprojektion; 18 Winkel-Inversionsprüfungen der Schrägprojektion.

Reale Browserinteraktionen: alle Folienanzahlen, Grenzfälle (50 %, gekreuzt 0 %, 45°-Zwischenfolie 12,5 %), echte Pointer-Drag-Ereignisse an allen drei möglichen Folien und an beiden im Zuckermodus (synchronisierte Zahlenfelder und Slider), alle Parameter per Dezimalkomma-Eingabe, Tastatur-Slider, NaN abgewehrt, Animation sichtbar anhand veränderter SVG-Feldkurve, Start/Pause, stabiler Pausenzustand, Anfang, Tempo, vollständiger Reset, alle Zucker-Presets inkl. beobachteter 0-%-Dunkelstellung und daraus ermittelter Konzentration.

16 echte Screenshots: je beide Modi auf 1024×768, 1366×768, 1920×1080 (CSS-Pixel) sowie auf 1366×768 bei DPR 1,25/1,5/2, plus eine Folie, gekreuzte Folien, drei Folien und Zuckerlösung in Dunkelstellung. Alle einzeln visuell geprüft, keine kollidierenden Bedienelemente oder Diagrammtitel in den finalen PNGs. Intensitätsnotation nach erster Sichtprüfung angeglichen und Animationsabbruchlogik für schnelle Start/Pause-Wechsel abgesichert; vollständiger Regressionsdurchlauf erneut bestanden. Keine externen Netzwerkrequests, keine Browserfehler.

SVG statt Matplotlib; leichte Darstellungsunterschiede ohne fachphysikalische/funktionale Abweichungen. Noch nicht untersucht: persönlicher Unterrichtstest auf dem nativen Windows-Schul-PC, Firefox/Safari und reale Messdaten mit konkreten Folien oder Lösungen. Kein GitHub-/Portal-/QR-Release vorgenommen.

**Nächster Schritt:** Persönliche HTML-Prüfung.
