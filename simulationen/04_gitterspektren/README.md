# IF04 – Gitterspektren und Auflösungsvermögen

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Skriptbezug: Kapitel 7.6, S. 7-11 bis 7-13 (PDF-Seiten 17–19).

- Weißlicht mit konstanter spektraler Dichte zwischen 380 und 780 nm. Inkohärente Intensitätssumme, symmetrische Gitterspektren einschließlich 0. Ordnung und additiver Überlagerung höherer Ordnungen.
- Sechs Gas-/Dampfquellen: Wasserstoff, Helium, Neon, Natrium, Quecksilber und Argon mit repräsentativen neutralen NIST-Linien; einstellbares Zweilinien-Spektrum und Presets für Hg- und Na-Dublett.
- Gitterkonstante und Linien/mm reziprok synchron, beleuchtete Spaltzahl, Schirmabstand, Wellenlänge, Linienabstand und Ordnung einstellbar. Exakte Position über sin α = kλ/g und d = a tan α, keine Kleinwinkelnäherung.
- Detailansicht zweier gleich starker Linien in der ausgewählten Ordnung, exaktes normiertes Mehrfachspaltprofil und inkohärente Summe, Rayleigh-Grenze R = kN.
- Schirmbild und Intensitätsprofil synchron zoombar durch Klick, Mausrad oder Zoom +/−; Gesamtbild und Startwerte stellen die Übersicht wieder her. Feineres Bild wird neu berechnet, nicht nur vergrößert. Die feste Bezugsintensität bleibt unverändert.
- Mehr beleuchtete Spalte N machen Hauptmaxima schmaler, ändern aber nicht deren Lage. Rayleigh-Grenze: Hauptmaximum der zweiten Linie am ersten Minimum der ersten; kleinster nach diesem Kriterium trennbarer Abstand Δλ = λ₁/(kN). Beide Erläuterungen stehen in der Oberfläche.
- Bildhelligkeit rein visuell einstellbar; relative spektrale Gesamthelligkeit separat quantitativ angezeigt.

**Primärdaten der Entladungsquellen:** [NIST Handbook of Basic Atomic Spectroscopic Data – Strong Lines of Mercury (Hg), Tabelle 2](https://physics.nist.gov/PhysRefData/Handbook/Tables/mercurytable2.htm). Ausgewählte Hg-I-Luftwellenlängen, Å in nm umgerechnet:

| Wellenlänge / nm | Tabellenintensität (relativ) |
|---:|---:|
| 404,6563 | 400 |
| 435,8328 | 1000 |
| 546,0735 | 500 |
| 576,9598 | 50 |
| 579,0663 | 60 |

Weitere Quellen (NIST Handbook, Strong Lines, Tabelle 2, Luftwellenlängen Å → nm, jeweils Auswahl neutraler Linien):
- [Wasserstoff H I](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable2_a.htm): 410,174; 434,0462; 486,13615; 656,28518 nm. Gleichgewichtet, weil unterschiedliche Intensitätsreferenzen und Feinstrukturkomponenten; die stärkeren Komponenten repräsentieren hier ihre Balmer-Linien.
- [Helium He I](https://physics.nist.gov/PhysRefData/Handbook/Tables/heliumtable2_a.htm): 402,6191; 447,1479; 471,3146; 492,1931; 501,5678; 587,56148; 667,81517; 706,51771; 728,135 nm. Gleichgewichtete Auswahl, keine Übertragung gemischter Tabellenintensitäten.
- [Neon Ne I](https://physics.nist.gov/PhysRefData/Handbook/Tables/neontable2_a.htm): 16 sichtbare ausgewählte Linien (540,05618 bis 724,51666 nm), Gewichtungen aus derselben Referenz SS04; genaue Werte in GAS_LINES im Quellcode.
- [Natrium Na I](https://physics.nist.gov/PhysRefData/Handbook/Tables/sodiumtable2.htm): 588,9950 und 589,5924 nm (Tabellenintensitäten 1000 und 500).
- [Argon Ar I](https://physics.nist.gov/PhysRefData/Handbook/Tables/argontable2.htm): neun ausgewählte Linien im roten Bereich (696,5431 bis 772,3761 nm), Gewichtungen aus N73; keine Ar-II-Linien.

Die Tabellenintensitäten sind nur repräsentative relative Gewichtungen innerhalb einer ausgewählten Quelle, keine Kalibrierung einer konkreten Lampe und kein Vergleich absoluter Lichtleistungen verschiedener Quellen. Beim Zweilinien-Preset wird die Intensität beider Linien absichtlich gleich gewählt, um Rayleigh zu erklären. Die Farben sind schematisch, nicht CIE-kalibriert.

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter. Start: [gitterspektren.py](gitterspektren.py) ausführen. Prüfungen: `python gitterspektren.py --test`, `python tests/test_reference.py`, `python tests/test_gui.py` (grafische Sitzung).

[Testbericht](TESTBERICHT.md) · [Weißlicht](tests/IF04_Weisslicht_1320x716.png) · [Hg-Linien](tests/IF04_Hg_1320x716.png) · [Rayleigh-Grenze](tests/IF04_Rayleigh_1320x716.png) · [Unaufgelöste Linien](tests/IF04_Unaufgeloest_1320x716.png) · [Na-Zoom mit 300 Spalten](tests/IF04_Na_Zoom_1320x716.png) · [Gleicher Zoom mit 2000 Spalten](tests/IF04_Na_Zoom_2000_1320x716.png)

**Spaltzahl:** N = 2–2.000 beleuchtete Spalte.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/04_gitterspektren/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/04_gitterspektren/gitterspektren.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/04_gitterspektren/gitterspektren.py)
