# IF03 – Fachlicher und technischer Testbericht

## Prüfumfang und Ergebnisse

| Prüfung | Tatsächlich durchgeführt |
|---|---|
| Unabhängige numerische Referenz | 14.400 Punkte, 360 Parameterkombinationen (Licht/Mikrowellen; N = 1, 2, 3, 4, 5, 10, 20, 100, 200); direkte komplexe Apertursummen, exakte Einspalt-Antiderivative und unabhängige 120-Punkte-Gauß-Legendre-Quadratur für geeignete integrierte Aperturphasen. Maximaler absoluter Intensitätsfehler 4,92·10⁻¹², komplexe Zeigersumme 7,15·10⁻¹², Quadratur 9,25·10⁻¹⁵. |
| Grenzfälle | 11/11 bestanden: N=1, Hauptmaximum I(0), asymmetrisches Schirmfenster, N=200 mit expliziten Hauptmaxima und mindestens 31 Abtastschritten zwischen benachbarten Nullstellen, N−1 Minima, fehlende Ordnungen, exakte Winkel und Wellenlängenmessung, zusammenhängende Apertur (b=g), ungültige Parameter. |
| GUI | 46/46 tatsächliche Tk-Prüfgruppen mit Xvfb, Maus- und Tastaturinteraktionen einschließlich PNG-Export bestanden; Ergebnisse siehe tests/gui-tests.log. |
| Anzeige | Tatsächliche Fensterbilder bei 1366×768, 1000×660 und 1920×1080; Vergleich bis zu sechs Kurven, Einzelspalt, fehlende Ordnung und Kreisbogendetektor. Pixelgleichheit der linken und rechten x-Achsengrenzen von Intensitätsdiagramm und Schirmbild automatisiert geprüft. |

## Erkannte und behobene Probleme

- Altversion: Normierung auf das Maximum des aktuellen Ausschnitts ließ die Intensitätskurve oberhalb der Hüllkurve erscheinen. Nun ungeachtet des Ausschnitts I/I(0). Unabhängiger Test mit Schirmbereich 1–2 mm.
- Altversion: 5000 äquidistante x-Punkte konnten schmale Hauptmaxima großer N verfehlen. Nun adaptives q-Raster inklusive exakter Maxima und Minima; unabhängige N=200-Prüfung.
- Neue Testversion: korrigierte Darstellungsüberlagerung der Legende und Ordnungszahlen, fehlerhafte anfängliche Schrift-/Text-Escapezeichen, Eingabefehler-/Reglersynchronisierung bei b>g, exakte Abbildung des Messorts auf den Schirm, eindeutige Helligkeitsanzeige und keine Wellenlängenmessung an ausgelöschten Ordnungen.
- Visuelle Prüfung: kompakte Fenster, vollständige Reset-Sichtbarkeit; Platzierung der Kreisbogendetektor-Beschriftung. Betroffene Tests erneut durchgeführt.

## Bewusst nicht geprüft bzw. Grenzen

Windows/Hardware-Praxistest und persönliche Freigabe stehen aus. Keine HTML-Version und keine offizielle Veröffentlichung. Keine Änderungen vorhandener Repositories, Portal-/QR-Dateien. Die Schirmbeleuchtung ist eine schematische Darstellung, keine radiometrische oder farbmetrische Validierung; Modellgrenzen und Parameter-/Abtastbegrenzungen siehe README.md. Exportdialog unter Xvfb für automatisierten PNG-Pfad ersetzt; echter Export wird über UI ausgelöst; keine visuelle Prüfung eines PDF-/SVG-Exports. Die vorhandene Toolbar wurde durch deutsche direkte Bereichssteuerung und Exportbutton ersetzt. Eine Prüfung der produktiven Altversion war rein lesend: alter Portal-Link, Python-Download und QR erreichbar, QR dekodiert auf alte URL; repräsentative Browserinteraktionen bestanden. Das alte Programm bleibt unverändert.

**Nächster Schritt:** Python-Testversion persönlich prüfen, insbesondere die Auswahl der Vergleichskurven und die virtuelle Messposition.
