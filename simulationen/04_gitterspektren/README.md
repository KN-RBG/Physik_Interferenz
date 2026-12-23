# IF04 – Gitterspektren und Auflösungsvermögen

**Entwicklungsstand:** Python-Prototyp getestet, persönliche Python-Freigabe ausstehend; keine HTML-Version, nicht offiziell veröffentlicht.

Skriptbezug: Kapitel 7.6, S. 7-11 bis 7-13 (PDF-Seiten 17–19).

- Weißlicht mit konstanter spektraler Dichte zwischen 380 und 780 nm. Inkohärente Intensitätssumme, symmetrische Gitterspektren einschließlich 0. Ordnung und additiver Überlagerung höherer Ordnungen.
- Hg-Linienspektrum mit fünf repräsentativen neutralen Quecksilberlinien; einstellbares Zweilinien-Spektrum sowie Preset für das Hg-Gelbdublett.
- Gitterkonstante und Linien/mm reziprok synchron, beleuchtete Spaltzahl, Schirmabstand, Wellenlänge, Linienabstand und Ordnung einstellbar. Exakte Position über sin α = kλ/g und d = a tan α, keine Kleinwinkelnäherung.
- Detailansicht zweier gleich starker Linien in der ausgewählten Ordnung, exaktes normiertes Mehrfachspaltprofil und inkohärente Summe, Rayleigh-Grenze R = kN.
- Bildhelligkeit rein visuell einstellbar; relative spektrale Gesamthelligkeit separat quantitativ angezeigt.

**Hg-Primärdaten:** [NIST Handbook of Basic Atomic Spectroscopic Data – Strong Lines of Mercury (Hg), Tabelle 2](https://physics.nist.gov/PhysRefData/Handbook/Tables/mercurytable2.htm). Ausgewählte Hg-I-Luftwellenlängen, Å in nm umgerechnet:

| Wellenlänge / nm | Tabellenintensität (relativ) |
|---:|---:|
| 404,6563 | 400 |
| 435,8328 | 1000 |
| 546,0735 | 500 |
| 576,9598 | 50 |
| 579,0663 | 60 |

Die Tabellenintensitäten dienen repräsentativen Gewichtungen und sind keine Kalibrierung einer konkreten Hg-Lampe. Die Farben sind schematisch, nicht CIE-kalibriert.

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter. Start: [gitterspektren.py](gitterspektren.py) ausführen. Prüfungen: `python gitterspektren.py --test`, `python tests/test_reference.py`, `python tests/test_gui.py` (grafische Sitzung).

[Testbericht](TESTBERICHT.md) · [Weißlicht](tests/IF04_Weisslicht_1320x716.png) · [Hg-Linien](tests/IF04_Hg_1320x716.png) · [Rayleigh-Grenze](tests/IF04_Rayleigh_1320x716.png) · [Unaufgelöste Linien](tests/IF04_Unaufgeloest_1320x716.png)
