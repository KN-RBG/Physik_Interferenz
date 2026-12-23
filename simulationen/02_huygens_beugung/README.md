# IF02 – Huygenssches Prinzip und Beugung

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Skriptbezug: Kapitel 7.2, S. 7-4 (PDF-Seite 10), Vorbereitung der Interferenz am Doppelspalt (7.3).

- Eine ebene Welle fällt auf einen veränderbaren Einzel- oder Doppelspalt. Wellenlänge und relative Spaltbreite werden unabhängig eingestellt; beim Doppelspalt ist zusätzlich der Mittenabstand g/λ per Regler und Zahleneingabe veränderbar. Beide Öffnungen tragen kohärent zum Feld bei. Der Mittenabstand ist mindestens die Spaltbreite, die Gesamtbreite höchstens 18 cm; bei b=g verschmelzen die berührenden Öffnungen zu einer einzigen Öffnung. Parameter werden bei Geometriewechsel passend begrenzt.
- Beim engen Spalt entsteht eine annähernde Kreiswelle mit vorwärts gewichteter Amplitude; beim breiten Spalt überwiegend eine ebene Front im geometrischen Durchlass, mit Beugung an den Rändern.
- Schematische vorwärts laufende Elementarwellen, resultierende Auslenkung und Wellenberge separat ein- und ausblenden; die Elementarwellen sind eine Auswahl der möglichen Erregerpunkte und nicht selbst die numerische Summe.
- Messschnitt hinter dem Spalt per Regler, Zahleneingabe oder Mausklick. Momentane Auslenkung und positive/negative Amplitudenhülle.
- Zeitlupe, Start/Pause, Anfang, Startwerte, Zeitschieber; Presets enger/breiter Spalt und „Zwei enge Spalte“ (b/λ=0,25, g/λ=2,5) zur sichtbaren Interferenz.

Das Modell ist eine idealisierte skalare 2D-Huygens-Superposition über die bekannte Apertur mit Hankel-Kern und Vorwärtsgewichtung; keine exakte Wasserwellen-Hydrodynamik. Vor dem Spalt wird nur die einfallende Welle gezeigt, Reflexion am Schirm ist nicht Bestandteil. Die unmittelbare Zone kleiner als 0,18 Wellenlängen hinter dem Spalt bleibt im Bild unaufgelöst. Die Darstellung verwendet eine feste normierte Farbsättigung; der Messschnitt zeigt die tatsächlichen normierten Werte. Die angenommene Phasengeschwindigkeit beträgt 12 cm/s, eine didaktische Konstante.

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter. Start: [huygens_beugung.py](huygens_beugung.py) ausführen. Prüfungen: `python huygens_beugung.py --test`, `python tests/test_reference.py`, `python tests/test_gui.py` (grafische Sitzung).

[Testbericht](TESTBERICHT.md) · [Enger Spalt](tests/IF02_Eng_1320x716.png) · [Breiter Spalt](tests/IF02_Breit_1320x716.png) · [Elementarwellen](tests/IF02_Elementarwellen_1320x716.png) · [Doppelspalt](tests/IF02_Doppelspalt_1320x716.png) · [Doppelspalt mit Elementarwellen](tests/IF02_Doppel_Elementarwellen_1320x716.png)

**Testergebnis:** 9/9 interne Modell-, 8/8 unabhängige Referenz- und 36/36 tatsächliche GUI-Prüfgruppen bestanden. Neun reale Screenshots, drei Fenstergrößen visuell überprüft. Direkter Dateistart unter absichtlich gesperrtem SciPy nachgewiesen; SciPy nur für optionalen unabhängigen Referenztest erforderlich. Persönlicher Windows-Test offen.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/02_huygens_beugung/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/02_huygens_beugung/huygens_beugung.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/02_huygens_beugung/huygens_beugung.py)
