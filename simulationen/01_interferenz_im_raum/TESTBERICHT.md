# IF01 – Prüfbericht Python

Prüfstatus: vorbereitet zur persönlichen Prüfung, nicht veröffentlicht.

## Überarbeitung nach persönlicher Prüfung

„Gleiches A“ durch verständliche Modellnamen und direkt sichtbare Erläuterung der Amplituden ersetzt; Farbskala für vorzeichenbehaftete Momentanauslenkung (blau negativ, weiß null, rot positiv; ausdrücklich keine Intensität) und separate Skala für Schwingungsamplitude hinzugefügt. AB-Intensitätsdiagramm entfernt und Wellenbild vergrößert, AB-Mikrofon und übrige Funktionen erhalten.

## Tatsächlich ausgeführte Prüfungen

- **8/8 unabhängige Modelltestgruppen** erfolgreich: 300 Fälle gegen I/I₀ = 2+2 cos(φ₂−2πΔs/λ) und Dreiecksungleichung; 1-Sender-Grenzfall; 1/r-Amplitude und Maskierung; 7 exakte Linienzahl-Grenzfälle; 40 Kombinationen von Abstand, Phase und Linienart mit Hunderte-Stützpunkt-Prüfung je Linie; d=0 für φ₂=0°/180°; Linksdrehung; vorzeichengetreue Farbzuordnung (blau negativ, rot positiv, weiß null) mit tatsächlichem Matplotlib-Farbmodell.
- **72/72 reale Tk-GUI-Prüfungen** bestanden (24 je 1000×690, 1336×738, 1600×900). Eingabe per Return mit Dezimalkomma, ungültige NaN-Eingabe, Begrenzung, Scale-Synchronisation, Klick im Feld und AB-Fixierung im Feld, neue Amplitudenerklärung und Farbskalen, Entfernung des Intensitätsdiagramms, Schallmodus, Einzelquellenkurven, Zeitfortschritt, Start/Pause, Anfang, vollständiger Reset und Anzeige des Grenzfalls.
- **9 echte Tk-Screenshots** dreier Auflösungen und Zustände persönlich visuell gesichtet: Wellenwanne, 1/r-Schallkarte und vollständige Auslöschung bei d=0/180°. Nach dem ersten Versuch abgeschnittenen Knopf/Titel korrigiert, anschließend robuste Timer-Reihenfolge gegen langsame Zeichenzyklen; alle betroffenen Prüfungen vollständig wiederholt. Abschließend keine abgeschnittenen Steuerelemente, Diagramm-/Achsentitel oder Legenden beobachtet.
- **1/1 tatsächlicher Direktstart** der Python-Einstiegsdatei mit `python interferenz_im_raum.py` erfolgreich, reales Fenster und Screenshot IF01_Direktstart.png, keine Laufzeitfehler im Log. Alle zehn Screenshots visuell geprüft.
- Prüfnachweis: tests/test_model.py, tests/model-tests.log, tests/test_gui.py, tests/gui-tests.log, tests/run_gui.sh, tests/run_direct.sh, tests/direct-start.log, tests/direct-app.log, tests/IF01_*.png.
- Python SHA-256: `f29310c0e6db90c2726111ff31b023125c01bd45117a8887080b5a4c3f683396`.

## Sollwerte

Bei λ=0,8 m und gleichphasigen Sendern: d=0,399 m → 1 Max., 0 Min.; d=0,4 m → 1 Max., 2 Min. (axiale Halbgeraden); d=0,8 m → 3 Max., 2 Min.; d=1,2 m → 3 Max., 4 Min. (2 axiale Minima). Bei d=0, Δφ=180° ist die Summe überall Null; bei d=0, Δφ=0° beträgt die Amplitude überall 2. Ein Sender mit Einheitsamplitude ergibt I/I₀=1. Für 1/r-Abnahme bei d=2 m, P=(2 m,0), sind die Amplituden 1/3 und 1; Gegenphasigkeit führt bei tatsächlich entgegengesetzten lokalen Zeigern nicht zu vollständiger Auslöschung.

## Grenzen / nicht durchgeführt

Modellannahmen siehe README (keine Einschaltfront, Reflexion, Dispersion; 1/r-Nahbereich ausgeschlossen; fest begrenzte Farbskala). Python-Tests auf Linux in echter Tk/Xvfb-Anzeige, kein physischer Windows-PC-Test und keine Browser-/HTML-Tests vor Python-Freigabe. Keine Messung realer Wellenwanne oder Lautsprecher, keine Aussagen über tatsächlichen dB-Schalldruckpegel. Die Zeigerachsen stellen dimensionslose relative Amplitudenkomponenten dar. Beim Verschieben eines Messpunktes wird der bisherige sichtbare Kurvenabschnitt neu berechnet.

## Empfohlener nächster Schritt

Python-Prototyp persönlich prüfen und bei Zustimmung HTML-Umsetzung freigeben.
