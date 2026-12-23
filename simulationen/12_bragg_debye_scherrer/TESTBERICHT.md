# IF12 – Testbericht Python-Prototyp

Python-SHA-256: 19e9bf6427a78a2340c83dc003b2d5baedbf8600c364d99b3a4548f7543ba42d

## Überarbeitung nach persönlicher Rückmeldung

Eigenes Netzebenenbild in beiden Modi unmittelbar unter dem d-Regler: drei parallele Atomlagen, senkrechter Doppelpfeil zwischen benachbarten Ebenen, aktueller Abstand in pm, proportionaler grafischer Abstand. Bragg-Strahlenskizze ebenfalls mit d synchronisiert, physikalische Funktionen unverändert. GUI-Prüfung von 80/400 pm, exakt 5:1 gezeichnetem Ebenenabstand, direkten Eingaben und Schieberegler, senkrechter Pfeilgeometrie, drei parallelen Ebenen und 24 Atompunkten, korrekter Zuordnung zur Eingabe, Rücksetzen und Pulvermodus. Kompakte Statusmeldung und Beschriftung nach Sichtprüfung angepasst.

## Tatsächlich durchgeführt

- 9/9 Modelltests, u. a. Grenzordnung bei θ = 90°, unzulässige Ordnungen, N = 1, Hauptmaxima, Nullstellen, inverse Messformeln, 2θ und Schirmprojektion.
- 13.014 unabhängige komplexe Zeigersummenfälle mit direkten Sinus-/Kosinus-Summen, N = 1–40, d = 80–400 pm, λ = 50–250 pm und Winkeln 0–90°. Maximale absolute normierte Intensitätsabweichung 2,17 · 10⁻¹³.
- 320 unabhängige Ordnungs- und inverse Messfälle inkl. Gleichheit und unmöglicher Ordnung; 75 Pulverfamilien-, Kegelwinkel- und Schirmprojektionsfälle inkl. Rückstreuung und fehlender Linien; zusätzlich 15 erste Nullstellen nahe Hauptmaxima zur Prüfung der Verengung bei zunehmender Ebenenzahl.
- 57/57 tatsächliche Tk-GUI-Prüfgruppen unter Linux/Xvfb. Beide Modi, Parameterregler und direkte Eingaben, Ganzzahligkeit, ungültige Werte, Bereichsgrenzen, Phasorsumme, Winkelscan, theoretisches Maximum, N = 1, 16 Ordnungen, θ = 90°, unmögliche Ordnung, Pulverfamilien und Vorwärts-/Rückwärtsprojektion, Start/Pause/Anfang/Startwerte sowie automatische Endlage. Separate direkte Startprüfung. PC-Ansichten 1000×660, 1336×738 und 1600×900, elf reale Screenshots visuell geprüft.
- Visuelle Erstprüfung zeigte eine ungünstige Pulver-Achsenskalierung und nicht ausgerichtete Tabellenwerte. Korrigiert, Maximalwinkel in Abtastung ergänzt, wissenschaftliche Potenzschreibweise für extreme abgeleitete Werte, Legende und kompakte Darstellung verbessert; betroffene Prüfungen erneut durchgeführt.

## Theoretische Prüfung

Geometrie und Gleichung gemäß Skript 7.14: δ = 2d sin θ, θ zur Netzebene, 2θ zwischen Strahlrichtungen. Normierte N-Zeigersumme und regulärer sinc-Grenzwert an ganzzahligen q. Einzelne Ebene ergibt keine Interferenz. Reelle positive Ordnung nur mλ ≤ 2d. Bei endlicher N werden die Maxima in q schmaler; Winkelabbildung nahe 90° nichtlinear. Pulvermodus: illustrative d-Familien und erste Ordnung, Achsenschnitt beider Kegelränder, Winkelkarte statt falscher ebener Schirmabbildung. Projektion nur bei 2θ < 90°.

## Grenzen

Keine reale Röntgenstrahlungsleistung, keine reale Geräteauslegung oder Messung; gleiche kohärente Ebenenbeiträge, keine Materialstreufaktoren. Pulver-Linienhöhen und -breiten nur schematisch. Kein nativer Windows-Test, kein Browser-Test (Python-Freigabe noch ausstehend).

Empfohlener nächster Schritt: Persönliche Prüfung des Python-Prototyps.
