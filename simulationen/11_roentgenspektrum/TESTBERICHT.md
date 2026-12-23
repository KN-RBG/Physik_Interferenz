# IF11 – Testbericht

## Fachliche Überprüfung

Tatsächlich durchgeführte unabhängige SI-Referenztests: 56/56 Prüfgruppen, 12.423 spektrale Dichtewerte über 41 virtuelle Energien und 101 relative Photonenergien in drei Achsendarstellungen. Maximaler absoluter Fehler gegenüber einer unabhängigen Rechnung in Joule/Metern/Hertz: 4,44·10⁻¹⁶ (in den jeweils angezeigten Dichte-Einheiten). Numerische Quadratur bestätigte für jede der 41 Energien die Normierung auf 1 in allen drei Koordinaten; der endliche sichtbare Wellenlängenanteil wurde unabhängig integriert. Grenzenergie, Grenzwellenlänge und Grenzfrequenz sowie Dichte null außerhalb des physikalischen Bereichs, Materialwechsel, Unter-/Gleich-/Überschreiten der K-Ionisationsschwelle, invarianten Linienenergien und Achsenumrechnung geprüft. NIST SRD 128 für Cu und Mo tatsächlich gelesen (Quellen und verwendete Werte in README.md). Keine Behauptung realer absoluter Intensitäten oder Photonenzahlen.

## Technische Prüfung

34/34 tatsächliche Tk-GUI-Prüfgruppen: Eingabefeld und Slider synchron, Eingabefehler, Materialwechsel, alle drei Achsen, Linien unterhalb der Schwelle ausgeblendet, Linienpositionen bei Energieänderung unverändert, Vergleich festhalten/entfernen, alle drei Sichtbarkeitsoptionen, vollständiger Reset und pixelgenaue Zuordnung der Kontinuums- und Linienachsen. Keine Callbackfehler. Acht tatsächliche GUI-Screenshots bei 1366×768, 1000×660 und 1920×1080 visuell geprüft. Zusätzlich 1/1 direkter Start des tatsächlichen Benutzer-Einstiegspunkts roentgenspektrum.py mit sichtbar gestarteter Wellenlängenansicht (separater Screenshot und Log).

## Korrekturen und Wiederholungsprüfungen

- Persönliche Rückmeldung: Wellenlänge als voreingestellte Achse beim direkten Start und Reset. Andere Achsen, Modellwerte und Funktionen unverändert. Tatsächliche Grenzmarke und Linienkoordinaten nach Reset geprüft.

- Kompaktfenster: links abgeschnittene y-Beschriftung durch großzügigeren Diagrammrand korrigiert.
- Wellenlängendarstellung: adaptiver Ausschnitt für bessere Trennung enger Linien; angezeigte Energiedichte bleibt global normiert, sichtbarer Flächenanteil separat.
- Schalenbild: Linienenergien und Legende visuell getrennt; K-Schalenenergie und K-Schalenlabel neu positioniert. Bragg-Hinweis in kompakter Ansicht vollständig sichtbar gemacht und automatisiert geprüft.
- Vollständige unabhängige SI- und GUI-Tests nach den Korrekturen erneut durchgeführt. Protokolle im Verzeichnis tests.

## Ausstehend / Einschränkungen

Persönlicher Windows-Praxistest und Python-Freigabe ausstehend; keine HTML-Version. Ein Lehrmodell, keine Vorhersage des gemessenen realen Röntgenspektrums. Keine Hardware-, Gerätebetriebs-, Dosis- oder Strahlenschutzplanung und keine absoluten Intensitäten. Zwei ausgewählte charakteristische Linien, nur deren Lage, keine Liniengewichte oder Breiten. Keine Bragg-Messung, denn diese folgt in separater Simulation IF12 und ist von der Emission fachlich zu unterscheiden. Die produktiven bestehenden Simulationen, GitHub und das Portal wurden nicht geändert.

**Empfohlener nächster Schritt:** persönliche Prüfung und Python-Freigabe.
