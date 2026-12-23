# Testbericht IF04 – Gitterspektren und Auflösungsvermögen

**Fachliche Konzeption.** Skript 7.6: farbabhängige Beugung, Spektren höherer Ordnung, Linienspektren und Auflösungsvermögen. Mit g in nm und q = g sin(α)/λ ist das normierte Intensitätsprofil eines idealen gleichmäßig beleuchteten Gitters mit N schmalen Spalten

\[
I(q)/I_0=\left[\frac{\sin(N\pi q)}{N\sin(\pi q)}\right]^2.
\]

An den Hauptmaxima (ganzzahlige q) wird der korrekte Grenzwert 1 verwendet. Die ersten Nullstellen liegen bei q=k±1/N. Für das Auflösungsdetail wird die scheinbare Wellenlänge λ* = g sin(α)/k verwendet; beide Profile und ihre inkohärente Summe werden ohne Kleinwinkelnäherung berechnet. Das Rayleigh-Kriterium λ₁/(kN) entspricht dem ersten Minimum der ersten Linie am Maximum der zweiten. Eine Ordnung mit |kλ/g|≥1 erzeugt keine endliche Position auf einem ebenen Schirm, auch wenn der Grenzfall tangential propagiert. Der Schirmausschnitt umfasst ±70°.

Weißlicht: inkohärente gewichtete Summe von 2401 Wellenlängen (Trapezregel über gleichmäßige spektrale Dichte). Gas-/Dampfquellen H, He, Ne, Na, Hg, Ar: repräsentative neutrale Luftwellenlängen aus NIST-Primärtabellen (Links und Datenauswahl in README). H/He gleichgewichtet wegen unterschiedlicher Intensitätsreferenzen/Feinstruktur; Ne/Na/Hg/Ar tabellierte relative Gewichte innerhalb einer jeweiligen Quelle, nicht lampenkalibriert. Hg-I: fünf repräsentative sichtbare Linien und relative Intensitätsgewichte aus [NIST, Strong Lines of Mercury, Tabelle 2](https://physics.nist.gov/PhysRefData/Handbook/Tables/mercurytable2.htm), Luftwellenlängen; vollständige Werte in README. Für die stabil dargestellte Schirmübersicht werden monochromatische Intensitäten über jedes Beobachtungsbin integriert, in der Variablen q statt x (ausdrücklich kleine Bin-Näherung); selbst bei N=2000 gehen Maxima nicht durch bloße Punktabtastung verloren. Die lokale Auflösungsansicht besitzt zusätzliche 1201 Stützstellen je Linie, unabhängig von der Linienbreite. RGB-Farben qualitativ, Bildhelligkeit visuell gegen Maxima außerhalb der 0. Ordnung angepasst und separat vom quantitativen Intensitätsdiagramm.

**Tatsächlich durchgeführte Modellprüfungen.** 7/7 interne Prüfgruppen (Hauptmaxima, Nullstellen, integrierte Profile, exakte Position, Rayleigh-Kriterium, Symmetrie, adaptive Peakauflösung). 7/7 unabhängige Referenzgruppen:
- 1152 direkte komplexe Zeigersummen: maximale absolute Abweichung 3,5694 · 10⁻¹³.
- 135 analytische Fourier-Binmittelwerte: maximale absolute Abweichung 6,717 · 10⁻⁵ nach Verfeinerung der Integrationsstützstellen.
- 1224 exakte Winkel-/Schirmpositionsfälle einschließlich unzulässiger Ordnungen.
- 12 adaptive Zweipeak-/Rayleigh-Fälle.
- 16 symmetrische, endliche additive Spektren einschließlich hoher Gitterzahl.
- Sechs Gasquellen, normierte Gewichte, 18 unabhängig analytisch geprüfte Zoom-Binmittelwerte.
- Neuauflösung eines schmalen Maximums bei festem Intensitätsbezug.

**Tatsächliche GUI-Prüfung.** 29/29 Tkinter-/Matplotlib-Prüfgruppen unter Linux/Xvfb. Startwerte, Nullordnung und Symmetrie, reziproke Dichte-/Gitterkonstanten-Eingaben, Regler, Hg-Modus, Gelbdublett, Rayleigh-Preset, hohe Spaltzahl/enge Linien, Schirmabstand, nicht mögliche Ordnung, Rayleigh außerhalb des Eingabebereichs, Bildhelligkeit, ungültige Werte, Rücksetzung. Vierzehn echte Screenshots in 1000 × 645, 1320 × 716 und 1800 × 950. Sichtprüfung ergab zunächst zu dunkle Spektralfarben und ein Eingabeproblem (Focus-Out einer gerundeten reziproken Größe konnte andere Eingabe zurücksetzen). Beide korrigiert, Diagrammtitel gekürzt, Integrationsstützstellen verfeinert. Vollständiger Modell-, Referenz- und GUI-Retest bestanden.

**Erweiterung nach Nutzerprüfung:** Quellen im Dropdown; Erklärung von N und Rayleigh im GUI. Zoom per Schirm-/Profilklick, Mausrad und Tasten; synchroner Ausschnitt beider Diagramme, feine Bin-Integration neu berechnet. Einheitlicher fester Bezug I₀ = idealer ungemittelter Spitzenwert der 0. Ordnung; Pixelmittelwert kann insbesondere im Gesamtbild niedriger sein, im Zoom wird nicht auf den Ausschnitt normiert. Farben behalten die globale Display-Skalierung und können in Nahansicht sättigen; quantitative Werte separat. Natrium-Dublett bei 300 und 2000 Spalten im gleichen Zoom illustriert die Auflösung ohne geänderte Peakposition. Alle acht Quellen und Zoom-Bedienungen getestet; erneut auf kompakte Tasten-/Textbreiten geachtet.

**Grenzen/ausstehend.** Idealisiertes Gitter ohne Einzelspalt- oder Blaze-Hülle, Absorption, Abbildungsfehler, Polarisation oder reale Spektrallinienbreite. Weißlicht ist eine illustrative konstante Dichte, kein gemessenes Glühlampenspektrum. Fünf ausgewählte Hg-I-Linien, tabellierte relative Intensität keine Lampenkalibrierung. Farbanzeige nicht farbmetrisch kalibriert; endliche Pixel-/Spektralauflösung in Übersicht, quantitative Auflösung im Detail. Persönlicher Windows-Unterrichts-PC-Test ausstehend. Keine HTML-Version, keine offizielle Veröffentlichung.

**Nachvollziehbarkeit:** Tests und Logs im Ordner tests/. SHA-256 der geprüften Python-Datei: `e402c0c10c8e838bff54ee58814a7db6462e9dd702eee2a8b99f6099a1986e68`.

**Empfohlener nächster Schritt:** Persönliche Prüfung des Python-Prototyps.
