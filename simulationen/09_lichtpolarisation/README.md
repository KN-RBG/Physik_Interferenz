# 09 – Polarisation des Lichts

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Kursstufe, JG1/JG2. Skript § 7.12 (S. 7-34, PDF-Seite 40), Anwendung Polarimetrie (S. 7-35, PDF-Seite 41). Abgrenzung zu EW09: ideal **absorbierende Polarisationsfolien**, unpolarisiertes Eingangslicht; keine reflektierende Drahtgitteranordnung.

## Start und Bedienung

`python lichtpolarisation.py` (Python 3, NumPy, Matplotlib, Tkinter, Pillow). Eigenständig ohne Zusatzdateien oder Internet. PC, empfohlen mindestens 1366 × 768. Wähle 1, 2 oder 3 Folien, bzw. Zuckerlösung. Jede vorhandene Folienachse lässt sich direkt in der Schrägansicht per Maus (Anklicken oder Ziehen der Achse), per Regler und per Zahleneingabe verändern. Enter oder Fokuswechsel übernimmt den Wert. Positive Winkel von +y nach +z, bezogen auf die markierte **Durchlassachse** (nicht Absorptionsachse). Die Orientierung ist modulo 180° äquivalent.

- Parallel, gekreuzt und 45°-Zwischenfolie sind Beispiele. Für zwei Folien bleibt die mittlere Folie aus dem Strahlengang entfernt; Anwahl 3 stellt sie wieder hinein.
- Helligkeit des Schirmflecks, Intensitätskette, Absorption und Malus-Kurve sind laufend gekoppelt. Die Bildschirmgraustufe wird qualitativ gammaangepasst; exakte Intensität in Prozent daneben.
- Start/Pause, Anfang (Animationsphase), Startwerte (beide Modi, alle Winkel und Parameter, Folienanzahl, Animationstempo und Phase); Zeitlupe ohne physikalischen Maßstab. Geometrie und Wellenlänge schematisch; die orangefarbenen Linien vor der ersten Folie sind repräsentative momentane Richtungen eines unpolarisierten Ensembles, keine gleichzeitig kohärenten Wellen. Hinter den Folien ist eine repräsentative lineare Feldschwingung mit relativer Amplitude proportional zur Quadratwurzel der Intensität dargestellt, inklusive signierter Projektion auf die jeweils neue Achse. Bei der Zuckerlösung dreht sich die Polarisation innerhalb der gezeichneten Küvette kontinuierlich.

## Physik

**Unpolarisiertes Licht und ideal absorbierende Folien:** Die Intensität hinter der ersten Folie ist unabhängig von deren Stellung immer I₁/I₀ = 1/2. Herleitung: isotrope Polarisation, Mittelwert von cos² β über 180° = 1/2. Hinter jeder weiteren Folie gilt das Malus-Gesetz I_neu = I_alt cos²(β_neu − β_alt). Die nicht durchgelassene Intensität wird ideal absorbiert, nicht reflektiert. Bei gekreuzten Folien ohne Zwischenfolie ist I₂ = 0. Bei P=0°, Zwischenfolie=45°, Analysator=90° ergibt sich I₃/I₀ = (1/2)(1/2)(1/2) = 1/8 = 12,5 %. Bei drei Folien bezeichnet die Malus-Kurve die Variation der letzten Folienachse bei feststehenden vorherigen Folien. Bei nur einer Folie ist die Kurve konstant 50 %.

**Optische Drehung:** verlustfreie idealisierte wässrige Saccharoselösung bei 20 °C, Natrium-D-Licht (~589 nm), Drehwinkel α = [α]·l·c. Gerundete spezifische Drehung [α] = +66,5 °·mL/(dm·g); l in dm, c als Massenkonzentration in g/mL. Der positive Winkel folgt der in der Oberfläche gezeichneten Koordinatenkonvention. NIST-Messreferenz: *Certification of Standard Reference Material 17g: Sucrose Optical Rotation*, NIST SP 260-217, S. 36 PDF, dort 66,522 ± 0,069 °·cm³/(g·100 mm) für 589,4400 nm bei 20 °C: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.260-217.pdf#page=36. Dieser Richtwert wird als konstant gesetzt, keine metrologische Kalibrierung realer konzentrierter Proben.

I_Schirm/I₀ = (1/2) cos²(β_A − β_P − α). Dunkelstellung β_A = β_P + α + 90° modulo 180°. Den Analysator von Hand oder per „Auf dunkel“ drehen. Wird die Dunkelstellung hinreichend genau erreicht, erscheint die daraus ermittelte Konzentration (maximaler Drehwinkel 66,5° < 90° beseitigt die modulo-180°-Mehrdeutigkeit in diesem Modell). Kein Absorptions- oder Streuverlust in der Küvette, keine Drehwinkeldispersion und kein Einfluss der Temperatur bzw. Konzentration auf den spezifischen Materialwert. Oechsle ist eine Dichteangabe, nicht die optische Drehung oder unmittelbar die Massenkonzentration; wird hier bewusst nicht berechnet.

## Prüfungen

`python tests/test_model.py` und unter Linux im Projektworkspace `bash tests/run_gui_tests.sh` (virtueller X-Server). Siehe TESTBERICHT.md.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/09_lichtpolarisation/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/09_lichtpolarisation/lichtpolarisation.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/09_lichtpolarisation/lichtpolarisation.py)
