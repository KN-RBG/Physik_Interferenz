# Testbericht IF10 – Dispersion am Prisma im Vergleich zum Gitter

**Datei:** dispersion.py  
**SHA-256:** 6b39544d41796fe11d6a332c271a5b5f01ae2dfe2b4fd925ff24f4f86baabf8c  
**Status:** Python-Testversion, persönliche Freigabe ausstehend, keine HTML- oder Portalveröffentlichung.

## Tatsächlich durchgeführt

| Prüfung | Resultat |
|---|---|
| Integrierte analytische Modelltests | 6/6 |
| Unabhängige Vektor-Snell-, Strahlgeometrie-, Medien- und Gitterfälle | 1546/1546 |
| Zusätzliche exakte Grenz- bzw. Mindestablenkungsfälle | 15/15 |
| Tatsächliche Tk-GUI-Prüfungen | 34/34 |
| Direkter Start der Standalone-Datei | Erfolgreich, Tk-Fenster nachgewiesen |
| Tatsächliche Tk-Screenshots visuell geprüft | 7/7 |

Unabhängige Referenz: Erhaltung tangentialer Wellenvektorkomponenten an den beiden Grenzflächen (vektorielles Snell-Modell unabhängig von den skalaren Prismaformeln), Spiegelrichtung im Totalreflexionsfall und Schnittpunkte mit der Prismengeometrie. Prüfung der Cauchy-Brechzahl, Medienwerte sowie der vorzeichenbehafteten Gitterwinkel. Enthalten 396 Totalreflexionsfälle, 1302 gültige und 244 ungültige Gitterordnungen. Maximaler Richtungsresidual 2,69·10⁻¹⁵, Ebenenresidual 3,34·10⁻¹⁶ (Modellkoordinaten), Snell-Residual 5,56·10⁻¹⁷. Zusätzliche Grenzfälle: exakt ±90° am Gitter, Übergang zu ungültigem Winkel, Mindestablenkung, konstante und normale Dispersion.

GUI-Prüfungen: sämtliche Slider/Eingabefelder, Komma-/Minus-Eingabe, ungültige Werte, korrekt synchronisierte Medienwerte, Dispersion aus/ein (B-Wert erhalten), weiße nullte Ordnung, nicht vorhandene Ordnung, Totalreflexion ohne erfundenen ausgehenden Strahl, Reset, Minimum-Preset, Wellenlänge per Diagrammklick; keine Tk-Ausnahme. Erste Sichtkontrolle zeigte abgeschnittenen Gittertitel und letzte Messwertzeilen bei kleiner Fenstergröße. Titel und Messwertzeilen gekürzt, redundante Modellzeile entfernt und sämtliche Prüfungen wiederholt.

Screenshots: Start, ausgewählte rote Wellenlänge, konstante Brechzahl, nullte Ordnung, Totalreflexion bei Standarddesktop; kompakt 1000×690 und breit 1920×1080 (nominale Anzeigegröße mit ggf. Fenster-Randabzug). Farben sind schematisch; beide Spektren verwenden dieselbe Winkelbetragsachse.

## Theoretische Grenzen

Fachlich klare Unterscheidung: Prisma-Dispersion entsteht durch Abhängigkeit n(λ₀); Gitteraufspaltung durch Beugung/Interferenz. Frequenz bleibt beim Übergang gleich, Geschwindigkeit und Wellenlänge im Glas ändern sich. Cauchy-Modell gilt hier nur im sichtbaren Lehrmodellbereich; keine Materialdaten, Gruppengeschwindigkeit oder Absorption. Auf der Prismenzeichnung werden ausschließlich echte Richtungswinkel verwendet; bei Totalreflexion ist der erste intern reflektierte Weg bis zur nächsten Grenze dargestellt, weitere Reflexions-/Austrittsversuche sind bewusst nicht verfolgt. Kein Fresnel-Intensitätsmodell, keine Auflösung, keine Intensitäten am Gitter. Nullte Ordnung und dispersionsfreier Prismafall sind unzerlegt, nicht physikalisch dunkle Spektren.

## Ausstehend

Windows-spezifische Tk/Schrift-/DPI-Darstellung und persönliche Unterrichtsprüfung ausstehend. Reale Tk-Fenster unter Linux/Xvfb geprüft. Keine HTML-Implementierung, kein GitHub-Schreibvorgang, keine Portaländerung.

**Empfohlener nächster Schritt:** persönliche Prüfung und Freigabe des Python-Prototyps zur HTML-Umsetzung.
