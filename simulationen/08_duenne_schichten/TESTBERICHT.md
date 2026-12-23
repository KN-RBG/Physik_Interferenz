# IF08 – Prüfbericht Python

Status: Python-Prototyp zur persönlichen Prüfung, nicht veröffentlicht.

## Tatsächlich durchgeführt

- **11/11 Modelltestgruppen** bestanden. Unabhängige Transfermatrix-Rechnung für 648 Kombinationen aus d, drei Brechungsindizes, Wellenlänge und Auftreffwinkel: Reflexion, Transmission und Energieerhaltung auf mindestens 11 Nachkommastellen; zusätzlich exakte Grenzfälle d=0 (alle Kohärenzmodi), identische Indizes, Viertelwellen-Entspiegelung, Phasensprünge und ausbleibende Teilreflexion, optischer Gangunterschied, inkohärente geometrische Intensitätsreihe, V-Gewicht und d≫L, Totalreflexionsabwehr, Farbnormierung, räumliche Dicken-/Winkelvariation sowie 8 spektrale Konvergenzfälle für dicke Schichten bis 15 µm gegen vierfach feinere spektrale Referenz.
- **69/69 echte Tk-GUI-Prüfungen** bestanden (23 je 1000×690, 1336×738, 1600×900). Eingaben, Dezimalkomma, ungültige Werte, Begrenzung, synchronisierter Slider, alle Schirm- und Kohärenzmodi, monochromatisch/weiß, Aktivierung der passenden Parameter, Kohärenzgewicht-Kurve, Startwerte und d=0. Keine unbehandelten Python-Fehler.
- **18 tatsächliche Tk-Screenshots** an drei Fenstergrößen persönlich visuell gesichtet: sechs Zustände (Start, monochromatischer Keil, farbige Dickenringe, Neigungsringe, maximaler Brechungswinkel, d=0). Anfangs entdeckte abgeschnittene Ziffer in der Wellenlängenformatierung korrigiert, Strahlskizze an steilen Brechungswinkel angepasst und d=0 als einfache Grenzfläche explizit gezeichnet. Spektrale Schrittweite von 5 nm auf 0,5 nm reduziert, um Abtastartefakte dicker Schichten zu vermeiden; abschließend gesamte Suite und Screenshots nachgetestet.
- Prüfnachweis: tests/model-tests.log, tests/gui-tests.log, tests/test_model.py, tests/test_gui.py, tests/run_gui.sh, tests/IF08_*.png.
- Python SHA-256: `cb26b98dfdc277fc6ff06824cfc08a17d2ab036ce1cba0a7adc1797c19a5feea`.

## Fachliche Sollwerte

- n₀=n₂=1, n₁=1,5, normaler Einfall und λ=550 nm: Viertelwellen-Schicht d=0,091666… µm ergibt R=14,7929… %, T=85,2071… % (genau ein Reflexionsphasensprung); halbe optische Wellenlänge ergibt R=0.
- Entspiegelung: n₀=1, n₁=1,5, n₂=2,25, λ=550 nm und d=0,091666… µm (beide Reflexionsphasensprünge π), R=0; bei d=0 ist der direkte Fresnel-Reflexionswert R=(1−2,25)²/(1+2,25)² ≈14,79 %.
- n₀=n₁=n₂ → R=0, T=100 %, kein intensitätsrelevanter Phasensprung.
- n₀=1, n₁=1,5, d=0,5 µm, θ₀=30° → Δs_opt=1,41421… µm.
- n₀=1,5, n₁=n₂=1, θ₀=40°: θ₁≈74,6°; kein totalreflektierter Strahl. Bei 60° (außerhalb des Bedienbereichs) lehnt der Modellkern den Fall ausdrücklich ab.

## Grenzen / nicht durchgeführt

s-Polarisation, exakter verlustfreier kohärenter Fresnel-/Airy-Mehrstrahlansatz und exakter inkohärenter Grenzfall; partielle Kohärenz nur phänomenologische konvexe Überblendung, nicht vollständige korrelationsoptische Mehrstrahlrechnung. Vereinfachte RGB-Farbsicht, keine reale Hg-Spektral- oder Bildschirmkalibrierung, keine Totalreflexion, Dispersion, Absorption oder anisotrope Glimmeroptik. Keine echte Labor- oder Windows-PC-Erprobung; tatsächliche Linux-Tk-Anzeige. HTML- und Browser-Prüfung erst nach persönlicher Python-Freigabe.

## Empfohlener nächster Schritt

Python-Prototyp persönlich prüfen und bei Zustimmung HTML-Umsetzung freigeben.
