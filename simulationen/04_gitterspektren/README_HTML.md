# IF04 – HTML-Testversion: Gitterspektren und Auflösungsvermögen

**Entwicklungsstand:** Python persönlich freigegeben, HTML-Testversion zur persönlichen Prüfung, keine offizielle Veröffentlichung.

[simulation.html](simulation.html) direkt im Browser öffnen; keine Installation und keine Netzverbindung erforderlich.

- Weißlicht mit inkohärenter Intensitätssumme, Wasserstoff, Helium, Neon, Natrium, Quecksilber, Argon sowie zwei einstellbare Linien. Hg-/Na-Dublett als Presets.
- Reziprok synchronisierte Linienzahl/Gitterkonstante, beleuchtete Spaltzahl, Schirmabstand, Wellenlängen, Ordnung und Bildhelligkeit.
- Symmetrische Spektren mit exakt berechneten Schirmpositionen, 0. Ordnung und additiven Überlagerungen höherer Ordnungen. Schirmbild und Intensitätsprofil per Klick oder Mausrad synchron vergrößern; echte feinere Neuberechnung, keine Neu-Normierung auf den Ausschnitt.
- Auflösungsdetail zweier gleich starker Linien, Rayleigh-Kriterium und Erklärung der Wirkung der Spaltzahl. Gesamtbild und Startwerte stellen die Übersicht wieder her.

NIST-Primärdaten aus den Tabellen „Strong Lines“ für [H](https://physics.nist.gov/PhysRefData/Handbook/Tables/hydrogentable2_a.htm), [He](https://physics.nist.gov/PhysRefData/Handbook/Tables/heliumtable2_a.htm), [Ne](https://physics.nist.gov/PhysRefData/Handbook/Tables/neontable2_a.htm), [Na](https://physics.nist.gov/PhysRefData/Handbook/Tables/sodiumtable2.htm), [Hg](https://physics.nist.gov/PhysRefData/Handbook/Tables/mercurytable2.htm) und [Ar](https://physics.nist.gov/PhysRefData/Handbook/Tables/argontable2.htm). Repräsentative neutrale Luftwellenlängen und Gewichtungen exakt wie freigegebene Python-Version; H/He gleichgewichtet wegen unterschiedlicher Intensitätsreferenzen/Feinstruktur, andere Gasquellen mit relativen Tabellengewichten. Keine Lampen- oder Farbkalibrierung.

[Testbericht](TESTBERICHT_HTML.md) · [Weißlicht](tests/IF04_HTML_Weisslicht_1366x768.png) · [Hg](tests/IF04_HTML_hg_1366x768.png) · [Rayleigh](tests/IF04_HTML_Rayleigh_1366x768.png) · [Na-Zoom mit 300 Spalten](tests/IF04_HTML_Na_Zoom_300_1366x768.png) · [Gleicher Zoom mit 2000 Spalten](tests/IF04_HTML_Na_Zoom_2000_1366x768.png)
