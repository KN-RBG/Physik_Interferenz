# IF13 – Python-Prüfbericht

Status: Python-Prototyp zur persönlichen Prüfung, nicht veröffentlicht.

## Tatsächlich ausgeführte Prüfungen

- **8/8 unabhängige Modelltestgruppen** bestanden. 175 Kombinationen von Quellenabstand und Punktkoordinaten gegen hochpräzise Decimal-Wurzelreferenzen (beide Wege, Gangunterschied, Dreiecksungleichung); exakte Achsen- und Quellpunkte, Zwischenbereich, Mittelsenkrechte, zusammenfallende Quellen, knapp neben der Achse, Spiegelung, Kreisradius und Kardinalwinkel sowie alle vier Punktvorgaben.
- **72/72 reale Tk-GUI-Prüfungen** bestanden (24 je 1000×690, 1336×738 und 1600×900): Dezimalzahleneingaben, ungültige Werte, Begrenzung, synchronisierter Regler, echtes Klick-/Ziehen-Ereignis, axiale Rastung, alle vier Presets, exakte ±d-Maxima, Kreisstart, Pause, Kardinalwinkel, bewegter Winkel, stabile Pause, Rückkehr zum freien Punkt per Maus, d=0 und vollständiger Reset.
- **1/1 tatsächlicher Direktstart** der Nutzerdatei `python gangunterschied.py` erfolgreich; reales Tk-Fenster nachgewiesen und aufgenommen, keine Laufzeitfehler im Direktstartlog.
- **13 echte Tk-Screenshots** persönlich visuell gesichtet: Start, rechte Verlängerung, Kreisfahrt und d=0 je drei Fenstergrößen plus Direktstart. In den ersten Runden zu langen Geometrietitel, abgeschnittene Presetbeschriftung, Überlagerung des Differenzwerts mit der Zahlenachse und Weglabelkollision an axialen Punkten erkannt. Korrigiert und die jeweils betroffenen Tests vollständig wiederholt. Abschließend alle gezeigten Steuerelemente, Weglabels, Achsen und Grenzfälle lesbar.
- Prüfnachweis: tests/test_model.py, tests/model-tests.log, tests/test_gui.py, tests/gui-tests.log, tests/run_gui.sh, tests/run_direct.sh, tests/direct-start.log, tests/direct-app.log, tests/IF13_*.png.
- Python SHA-256: `55e9641ce6865b796bdf8d27c4970bb99a5356cd87ee83b38a436dcc65e1b0cc`.

## Sollwerte

- d=2 m, P=(2,3 m,0): s₁=3,3 m, s₂=1,3 m, δ=−2 m, Betrag 2 m. Spiegelung links ergibt +2 m.
- d=2 m, P=(0,5 m,0): s₁=1,5 m, s₂=0,5 m, δ=−1 m.
- d=2 m, P=(0,1 m): beide Wege √2 m, δ=0.
- d=2 m, P direkt an S₂=(1 m,0): s₁=2 m, s₂=0, δ=−2 m.
- d=0: für jedes P gleiche Wege, δ=0, auch P=(0,0).
- Bei d=2 m und Kreisradius r=2,4 m: φ=0°/180° liefert δ=−2 m/+2 m; φ=±90° liefert δ=0.

## Grenzen / nicht durchgeführt

Nur exakte ebene Geometrie, keine Phase, Wellenlänge, Intensität, Wellenanimation oder Fernfeldnäherung. Kreisfahrt bewegt nur P; Tempo ist visuelle Wiedergabegeschwindigkeit. Snap beim Ziehen auf die Achsen erleichtert exakte Grenzfälle, freier Zahleneingabewert bleibt erhalten. Linux-Tk/Xvfb tatsächlich geprüft, kein physischer Windows-PC-Test und keine HTML-/Browser-Prüfung vor persönlicher Freigabe.

## Empfohlener nächster Schritt

Python-Prototyp persönlich prüfen und bei Zustimmung HTML-Umsetzung freigeben.
