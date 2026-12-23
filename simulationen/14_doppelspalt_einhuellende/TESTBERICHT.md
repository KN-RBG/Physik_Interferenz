# IF14 – Testbericht

## Tatsächlich durchgeführte fachliche Prüfungen

9.764 unabhängige komplexe Apertur-/Quadraturpositionen: numerische Gauss-Legendre-Integration (120 Knoten) beider räumlich versetzter Rechteckspalte. Maximaler absoluter Fehler der Feldamplituden 4,83·10⁻¹⁵, Intensitäten 6,33·10⁻¹⁵. Getestet wurden beide Einzelprofile, ihre inkohärente Summe, kohärente Hülle und Gesamtintensität.

26/26 numerische Grenzfallgruppen bestanden: exakte Normierung 1/4 + 1/4 bzw. 1/2 inkohärent und 1 kohärent; strikt innerhalb des Hauptmaximums gelegene sichtbare nominale Ordnungen für acht ganz- und nicht ganzzahlige g/b-Verhältnisse; exakte und beinahe fehlende Ordnungen getrennt; adaptive Abtastung bei engen Streifen; glatte Schleifen und Geometriegültigkeit bei beiden Animationsvariablen; exakte Orts-Winkel-Inversion; ungültige Spaltgeometrie zurückgewiesen.

## Tatsächlich durchgeführte technische Prüfungen

44/44 Gruppen echter Tk-GUI-Prüfungen: Original-Presets, maßstäbliche Aperturkanten, auf 1/4 deckungsgleiche Einzelprofile, getrennte Summen, tatsächlicher zeitlicher Sweep von b bzw. g, Pause/Fortsetzen, sämtliche Direkteingaben und Regler, ungültige Geometrie, beide Nullstellenklassen, Sichtbarkeit aller Kurven und Markierungen, vollständiger Reset, sichtbare Bedienelemente, pixelgleiche Profil-/Schirm-x-Achsen und keine Callbackfehler. Ein separater direkter Benutzerstart via doppelspalt_einhuellende.py wurde in echtem X11-Fenster geprüft. Sieben tatsächliche Screenshots (1366×768, 1000×660, 1920×1080) einschließlich Direktstart individuell visuell geprüft.

Der ursprüngliche CLI-Export wurde nach sämtlichen Korrekturen auch im finalen Stand tatsächlich ausgeführt: GIF mit 160 Frames à 40 ms und nachgewiesenen Bildänderungen zwischen Anfang/Mitte; MP4 mit 160 Frames, unabhängig per ffprobe bestätigt. Die Dateien wurden in einem temporären Verzeichnis erzeugt, das Ergebnisprotokoll bleibt erhalten.

## Erkannte Probleme und Korrekturen

- Original: künstliche Verdopplung der Einzelintensitäten und damit falsche physikalische Aussage, ihre Summe sei die kohärente Einhüllende. Korrigiert auf gemeinsame I₀-Normierung und getrennte inkohärente Summe.
- Original: Kennzahl int(2g/b)−1 auch bei nichtganzzahligem Verhältnis; korrigiert zu sichtbaren ganzzahligen nominalen Ordnungen mit strikter Hauptkeulengrenze. Nahe Abschwächung nicht mehr als exakt fehlend bezeichnet.
- Original: feste 4000 Punkte und Näherungen für Breite/Streifenabstand. Nun exakte Winkelgeometrie, adaptive Abtastung mit expliziten Ordnungen und Nullstellen.
- Neue GUI: überdeckte Spitzen/Legende, fehlende letzte Schirmgrenze und fehlerhafte Null am ganzzahligen Ordnungstext korrigiert. Kontinuierliche Timer-Neuplanung nach dem tatsächlichen Draw, eindeutige I₀-Definition, maßstäbliche Titelbeschriftung und Minimum-Legende ergänzt. Gesamte numerische und GUI-Prüfung erneut durchgeführt.

## Grenzen / ausstehend

Ideales Fernfeld ohne Nahfeld, absolute Intensität oder reale Farbwiedergabe. Die Hüllkurve und alle Kurven werden auf den theoretischen zentralen Zwei-Spalt-Wert der jeweiligen Parametereinstellung normiert. Sehr dicht benachbarte Streifen sind durch Bildschirmauflösung begrenzt; das Schirmbild verwendet schematische Rasterwerte. Bei langsameren Rechnern kann die tatsächlich sichtbare Bildaktualisierung langsamer sein als die Original-GIF-Framerate. Persönlicher Windows-Praxistest und Freigabe ausstehend. Kein HTML; keine GitHub- oder Portaländerungen.

**Empfohlener nächster Schritt:** persönliche Prüfung und Python-Freigabe der Nachbau-Testversion.
