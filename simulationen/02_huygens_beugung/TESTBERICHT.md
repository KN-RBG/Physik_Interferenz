# Testbericht IF02 – Huygenssches Prinzip und Beugung

**Fachliche Konzeption.** Skript 7.2 zeigt den Übergang von ebenen Wellenfronten zur gebeugten Welle hinter einem engen Spalt. Für den gewählten skalaren, stationären 2D-Helmholtz-Ansatz ist die normierte Aperturauslenkung gleich 1 im Spalt, 0 außerhalb. Für x>0 wird über die Apertur integriert:

\[
u(x,y)=\int_{-b/2}^{b/2}\frac{ik}{2}\frac{x}{r}H_1^{(1)}(kr)\,d\eta,\quad r=\sqrt{x^2+(y-\eta)^2},\quad k=2\pi/\lambda.
\]

Der auslaufende Hankel-Kern enthält die Vorwärtsgewichtung x/r. Im Fernbereich lautet die Huygens-Fresnel-Näherung (x/r) exp[i(kr−π/4)]/√(λr), nicht die naive isotrope Vollraumaddition. Für die zeitliche Auslenkung gilt s/s₀ = Re[u exp(−iωt)]. Die schematischen Halbkreise markieren ausgewählte Elementarwellenfronten; die angezeigte Resultierende wird aus der gewichteten komplexen Apertursumme berechnet, nicht aus einer geometrischen Einhüllenden als quantitatives Modell. Der Messschnitt zeigt momentane Auslenkung und Amplitudenhülle; keine Verwechslung mit Energiefluss oder Intensität. Wellenlänge, Spaltbreite und Messkoordinaten in cm, c=12 cm/s, T=λ/c; reale Wasserwellen können dispersiv sein.

**Tatsächlich durchgeführte Modellprüfungen.** 6/6 eingebettete Prüfungen (Spiegelsymmetrie, Maßstab, Phasenfortschritt, Quadraturkonvergenz, Grenzwerte, ebene Welle im breiten Aperturlimit). 6/6 unabhängige Referenzgruppen:
- 192 adaptive komplexe Quadraturfälle über λ, b/λ, Messabstand und Querkoordinate: maximaler absoluter Fehler 6,1787 · 10⁻⁸.
- Engspalt-/Punktquellenlimit, maximaler relativer Fehler 0,0010479.
- Vorwärts gewichtete Fraunhofer-Sinc-Hülle für große Abstände, maximaler Fehler relativ zur Mittelamplitude 0,0047422.
- Finite und stabile Felder an vier Parametergrenzen.
- 8001 unabhängige Hankel-Vergleichswerte gegen SciPy: maximale absolute Abweichung 1,9132 · 10⁻¹², relative Abweichung 8,2789 · 10⁻¹².
- Gauss-Legendre-Knoten und -Gewichte für 48, 144, 360 und 2400 Punkte gegen SciPy: maximale Fehler 1,1102 · 10⁻¹⁶ bzw. 1,7804 · 10⁻¹³.

**Tatsächliche GUI-Prüfung.** 23/23 Tkinter-/Matplotlib-Prüfgruppen unter Linux/Xvfb. Startwerte, physikalische Kurven, Start/Pause, Zeitregler, Tempo, Schnitt per Zahl und Maus, unabhängige Sichtbarkeit der drei Darstellungsoptionen, enger/breiter Spalt, Wellenlänge, Schieberegler, ungültige Eingaben, Ende/Neustart/Anfang und vollständige Rücksetzung. Sechs echte Screenshots in 1000 × 645, 1320 × 716 und 1800 × 950. Sichtprüfung ergab abgeschnittene Legende und kompakten Diagrammtitel; Legende unter die Diagramme verschoben und Aufteilung/Titel angepasst. Kompletter Modell-, Referenz- und GUI-Retest bestanden. Verzögerte Neuberechnung beim Ziehen der Aperturregler verhindert überflüssige Integration; Animation wird bei Änderung der Geometrie angehalten, Phase bleibt erhalten.

**Startkorrektur:** SciPy-Laufzeitabhängigkeit vollständig entfernt. Eigene konvergente J₁-/Y₁-Reihen für positive Argumente unter 12, asymptotische Hankel-Entwicklung darüber; Gauss-Legendre-Quadratur per Newton/Legendre-Rekurrenz. Referenzvergleich bestätigt Genauigkeit. Direktstart als tatsächliches __main__ mit absichtlich blockiertem SciPy-Import und sichtbarem Tk-Fenster erfolgreich; vollständige GUI-Prüfung ebenfalls mit dieser Sperre. Zusätzlich Rückfall für ältere Matplotlib-Contour-API und verständliche Fehlermeldung bei fehlenden Bibliotheken oder Startfehlern. Konkrete Ursache auf persönlichem Windows-PC nicht beobachtet; fehlendes SciPy war der plausible zusätzliche Abhängigkeitsunterschied.

**Grenzen/ausstehend.** Idealisiertes skalares Modell mit vorgegebener Apertur, kein exakter Flüssigkeitsmodellansatz, keine Rückreflexion vor dem Schirm, kein Mehrfachspalt (folgende Simulationen). Die ersten 0,18λ hinter der Apertur werden grafisch nicht ausgewertet; normierte feste Farbsättigung, tatsächliche Werte im Messschnitt. Persönlicher Windows-Unterrichts-PC-Test ausstehend. HTML und Veröffentlichung nicht freigegeben.

**Nachvollziehbarkeit:** Tests und Logs im Ordner tests/. SHA-256 der geprüften Python-Datei: `0e2f7052904974051250da8b17c9640c60c34e2ee5cb0e98bcd6f26fa5a02201`.

**Empfohlener nächster Schritt:** Persönliche Prüfung des Python-Prototyps.
