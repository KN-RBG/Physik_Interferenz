# Projektplan – Interferenzphänomene

Kapitelauftrag und Repository-Einrichtung bestätigt am 23.12.2026. Grundlage: *Phy_Kurs_5std_G8 - 07_Interferenz_Lehrer_KI.pdf*, Kapitel 7.1–7.15 (53 PDF-Seiten, Skript 7-1 bis 7-47). Das Lehrerskript bleibt privat.

## Unterrichtsreihenfolge

| Nr. | Simulation | Skript | Didaktisches Ziel |
|---|---|---|---|
| 01 | Interferenz im Raum | 7.1, 7-1–3 | Zwei kohärente Quellen, Interferenzhyperbeln, Gangunterschied, Zeigeraddition und Mikrofonmessung; Gleichamplitude/1/r als gekennzeichnete Modelle. |
| 02 | Huygenssches Prinzip und Beugung | 7.2, 7-4 | Ebene Front, Elementarwellen, Einzel-/Doppelspalt und Öffnungsbreite; vorwärts gewichtetes skalares Modell, enge/breite Spalte und kohärente Überlagerung. |
| 03 | Interferenz am Einzel-, Doppel- und Mehrfachspalt | 7.3–7.5, 7.7, 7-5–11, 7-13–14 | Modernisierung der bereits angebotenen Mehrfachspalt-Simulation; Hüllkurve, exakte Winkel, Zeigerdiagramm, Vergleich N und Mikrowelle/Licht. Stabile globale Normierung; alte URL/QR bei Veröffentlichung erhalten. |
| 04 | Gitterspektren und Auflösungsvermögen | 7.6, 7-11–13 | Weißlicht und Hg-Linien, exaktes Gittergesetz, Ordnungen, Überlagerung, Rayleigh R=kN, zwei nahe Linien; unabhängig vom allgemeinen Spaltmodell. |
| 05 | Michelson-Interferometer | 7.8, 7-15–25 | Ultraschall-Mitte und Laserringbild, Spiegelverschiebung und δ=2Δs; exaktes virtuelles Quellenmodell, radiale Intensität, virtuelle λ-Messung. |
| 06 | Wellenoptik, Fermat und Cornu-Spirale | 7.9, 7-26–30 | Direkter Weg, Reflexion und Brechung; optischer Weg, Phasorsumme, stationäre Laufzeit und Auswahl des Strahlenwegs, Modellgrenzen. |
| 07 | Räumliche und zeitliche Kohärenz des Lichts | 7.10/7.11, 7-31–33 | Beleuchtungsspalt, inkohärente Intensitätsmittelung, Sichtbarkeit; Wellenzüge mit Gangunterschied und Überlappung. |
| 08 | Interferenz an dünnen Schichten | 7.11, 7-33 | Reflexionsphasen, optischer Gangunterschied, farbige Reflexion und Transmission, Schichtdicke/n/Winkel, kohärente/inkohärente Grenzfälle. |
| 09 | Polarisation des Lichts | 7.12, 7-34–35 | Unpolarisiertes Licht, 1–3 absorbierende Polarisationsfolien, Malus, gekreuzte Folien und Zucker-POLARIMETRIE als begrenztes Modell; keine Wiederholung leitender Drahtgitter. |
| 10 | Dispersion am Prisma im Vergleich zum Gitter | 7.13, 7-35 | n(λ), zwei Brechungsflächen, farbiges Prisma- und Gitterspektrum, korrekte Ablenkrichtungen und Grenzen. |
| 11 | Röntgenspektrum | 7.14, 7-36, 7-39–45 | Relative Bremsstrahlungskurve, Duane-Hunt-Grenze, charakteristische Linien aus atomaren Übergängen vs Bragg-Messmaxima; idealisiert, keine reale Geräteauslegung. |
| 12 | Bragg-Reflexion und Debye-Scherrer | 7.14, 7-37–45 | Netzebenen, δ=2d sinθ, diskrete Phasorsumme, Glanzwinkel vs 2θ, Beugungspulver/Ringbild und virtuelle Bestimmung von λ/d. |
| 13 | Gangunterschied zweier Punktquellen | 7.1, 7-1–3 | Geometrische Vertiefung vor IF01: frei beweglicher Beobachtungspunkt und beide Weglängen, δ und Betrag von δ ≤ d, Gleichheit auf den Verlängerungen, Animation. |
| 14 | Doppelspalt – Einhüllende und fehlende Ordnungen | 7.3–7.5, 7-5–11 | Vertiefung nach IF03: synchronisierte Animation von Spaltbreite und -abstand, deckungsgleiche Einzelspaltmuster, kohärente Einhüllende, fehlende Ordnungen und Schirmbild. |

Ergänzung vom 23.12.2026 nach persönlicher Python-Prüfung: Die ursprünglichen Nummern und Dateipfade bleiben stabil. Empfohlene didaktische Reihenfolge bei späterer freigegebener Portal-Integration: 13, 01, 02, 03, 14, 04, 05, 06, 07, 08, 09, 10, 11, 12.

## Abgleich und fachliche Vorgaben

- Bestehendes Portal: „Interferenz am Mehrfachspalt“ (HTML, Python und QR erreichbar). IF03 ist eine Weiterentwicklung, keine zusätzliche Duplikat-Karte. Fehler der lokalen Fensternormierung: Gesamtintensität kann die Hüllkurve unphysikalisch überragen. Im neuen Modell globale Normierung, Hauptmaxima in der Abtastung und Deckung von Schirmbild und Intensitätsdiagramm prüfen. Historische URL, QR-Code und alte produktive Dateien bleiben bis zur Freigabe unverändert. Vorhandener Mehrfachspaltvergleich (N=2,3,4,5,10,20) wird integriert. Nutzerwunsch: a=Schirmabstand, g=Spaltabstand, b=Spaltbreite, wählbarer Schirmbereich; im Spaltmodell keine redundante Gitterkonstantenanzeige/Striche pro mm.
- EW08/09 decken Mikrowellenreflexion, Brechung und Drahtgitterpolarisation ab; IF06/09/10 sind fachlich abgrenzbar (Wellen-/Strahlenoptik, Lichtfolien/Polarimetrie, Dispersion). Mechanische Wellen IF01 als räumliches Modell, nicht erneute eindimensionale Wellenüberlagerung.
- Kapitel 7.15 ist eine reine Übersicht des EM-Spektrums; keine weitere Simulation erforderlich. Historische c-Messungen im Skript sind GFS, keine eigene Pflichtsimulation.
- Physikalische Präzisierungen: Bei d<λ entfällt das 1. Maximum, aber Minima bei d≥λ/2 bleiben möglich; Nebenmaxima bei großem N nicht pauschal null; Interferenz von unabhängigen Quellen über Intensitätsmittelung; Fermat stationäre Laufzeit, nicht stets global kürzeste. Röntgen-Emissionslinien entstehen durch atomare Übergänge; Bragg-Reflexion erzeugt die winkelabhängigen Messmaxima. Modellgrenzen sichtbar benennen.
- Deutsche GUI, Dezimalkomma, wissenschaftliche Potenzen, korrekte Indizes/Einheiten, Schieberegler und direkte Eingabe sofern sinnvoll; PC-Layout, Reset und Animation mit progressivem Kurvenaufbau wo passend. Numerische Referenzen und tatsächliche GUI-Tests, mehrere Fenstergrößen, Screenshots. HTML erst nach Python-Freigabe, offizielle Veröffentlichung erst nach persönlicher HTML-Freigabe. Entwicklungsdateien ausschließlich main.
- IF14 basiert auf Marios bereitgestelltem Python-Animationsbeispiel. Die ursprüngliche grafische Skalierung wird korrigiert: bei Normierung auf das kohärente zentrale Doppelspaltmaximum ist jede Einzelintensität 1/4 der Einhüllenden, die inkohärente Summe 1/2, die kohärente konstruktive Einhüllende 1. Keine künstliche Verschiebung der Einzelspaltmuster im Fraunhofer-Fernfeld.
