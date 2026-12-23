# IF11 – Röntgenspektrum

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Bezug: Unterrichtsskript Kapitel 7.14, Röntgenstrahlung und Bragg-Reflexion (Abschnitte zu Grenzwellenlänge, Bremsspektrum, charakteristischen Linien und Materialabhängigkeit). Die Simulation behandelt ausschließlich die **Emissionsphysik**, nicht die Apparatur, Detektion, Dosis oder praktische Betriebsbedingungen.

## Modell und Bedienung

Die virtuelle Elektronenenergie E_B = e U_B legt die maximal mögliche Photonenenergie fest: E_max = E_B, f_max = E_B/h, λ_min = hc/E_B. h, c und e sind exakte SI-Definitionskonstanten.

Das Bremskontinuum ist ein idealisiertes normiertes Kramers-artiges **Energieverteilungsmodell** (keine Photonenzahldichte):
p_E(E) = 2(E_B − E)/E_B² für 0 ≤ E ≤ E_B, sonst 0. Das Integral über alle Photonenenergien ist 1. Es beschreibt ausschließlich die relative Form unter der Modellannahme. Es macht keine Aussage zur absoluten Intensität oder zu einer Zunahme der Gesamtstrahlungsleistung. Bei Umschalten der Achse gilt p_λ = p_E(hc/λ) hc/λ² bzw. p_f = p_E(hf) h unter Verwendung der jeweils angezeigten Einheiten. Die λ-Achse zeigt einen endlichen Ausschnitt und blendet den enthaltenen Flächenanteil ein. Keine willkürliche erneute Normierung auf die sichtbaren Maxima. Ein festgehaltener Vergleichswert bleibt über Achsenwechsel erhalten.

Kα₁ (L₃→K) und Kβ₁ (M₃→K) entstehen bei Besetzung einer K-Schalen-Lücke. Die beiden ausgewählten Linienmarken zeigen **nur ihre Lage**, keine Intensität oder relativen Liniengewichte. Im vereinfachten Modell erscheinen beide erst oberhalb der materialabhängigen K-Ionisationsschwelle. Die Spannung verschiebt die Grenze des Kontinuums, nicht die Energien der atomaren Übergänge. Andere Linien (einschließlich Kα₂), natürliche Linienbreite, relative Linienintensitäten, Resonanzen, Absorption und Detektorantwort bleiben bewusst unmodelliert. Das Schalenbild ist schematisch und nicht maßstabsgetreu.

Bragg-Reflexion analysiert die emittierte Strahlung – sie erzeugt die charakteristischen Linien nicht. Die Formulierung im Skript auf Seite 7-37, die charakteristische Linien mit Beugungsmaxima unterschiedlicher Ordnung gleichsetzt, sollte fachlich korrigiert werden. Das spätere eigenständige Bragg-Modell behandelt die Beugungsmessung.

### Atomdaten, NIST SRD 128

| Material | K-Ionisationsschwelle, keV | Kα₁, keV | Kβ₁, keV |
|---|---:|---:|---:|
| Cu | 8,9805 | 8,0478227 | 8,905413 |
| Mo | 20,0005 | 17,479372 | 19,60834 |

Experimentelle Direktwerte aus [NIST X-Ray Transition Energies: Cu](https://physics.nist.gov/cgi-bin/XrayTrans/search.pl?element=Cu&trans=All&units=eV) und [Mo](https://physics.nist.gov/cgi-bin/XrayTrans/search.pl?element=Mo&trans=All&units=eV), jeweils KL₃, KM₃ und Festkörper-K-Kante. Für Cu ist der experimentelle KM₂,₃-Wert in der KM₃-Zeile angegeben (nicht separat aufgelöst). Für die K-Kanten werden die experimentellen Festkörperreferenzwerte gewählt. UI-Werte sind didaktisch gerundet.

## Ausführung

Python 3, NumPy, matplotlib, Pillow und Tkinter. Start: roentgenspektrum.py ausführen. Netzverbindung nicht erforderlich.

- Direkte Eingabe und Slider für virtuelle Energie; Material und spektrale Achse auswählen.
- Kontinuum, Linien und Grenzmarke einzeln schalten; Vergleichsenergie festhalten und entfernen.
- Die Anwendung startet grundsätzlich mit der Wellenlängenachse. Standardwerte stellen sämtliche Bedienelemente einschließlich der Wellenlängenachse wieder her; Photonenenergie und Frequenz bleiben auswählbar.
- Prüfscripte: python tests/test_reference.py (zusätzlich SciPy); python tests/test_gui.py bei verfügbarer grafischer Sitzung; python tests/test_entrypoint.py auf X11 für direkten Programmstart oder bash tests/run_gui_tests.sh.

**Grenzen:** rein konzeptionelles Modell; keine reale Röhrenspannungswahl, kein Hardwareentwurf, keine Dosimetrie, Sicherheitsempfehlungen, Betriebsplanung, Messwerte oder absolute Intensitäten. Materialeffekte auf die Bremsstrahlung (außer ihrer normierten relativen Form) sind bewusst nicht enthalten.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/11_roentgenspektrum/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/11_roentgenspektrum/roentgenspektrum.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/11_roentgenspektrum/roentgenspektrum.py)
