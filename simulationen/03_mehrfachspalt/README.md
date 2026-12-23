# IF03 – Interferenz am Einzel-, Doppel- und Mehrfachspalt

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

Bezug: Unterrichtsskript Kapitel 7, Abschnitte 7.3–7.5 und 7.7. Modernisierung der bestehenden Simulation (kein zusätzlicher Portaleintrag vorgesehen), unter Berücksichtigung der Originaldateien im privaten Repository `KN-RBG/Interferenz-am-Mehrfachspalt`: `Mehrfachspalt_GUI.py` und `Mehrfachspalte im Vergleich.py`. Der Portaleintrag wird modernisiert, die historische URL samt QR-Code über einen Kompatibilitäts-Wrapper erhalten; die ältere Python-Datei bleibt unverändert.

## Bedienung

- Licht–Schirm: Spaltzahl 1–200; Spaltbreite *b*, Spaltmittenabstand *g*, Schirmabstand *a*, Wellenlänge λ und frei wählbare Schirmgrenzen. Regler und Eingaben sind synchronisiert, Dezimalkomma oder Punkt möglich. Die Reglerbereiche erweitern sich bei gültiger Direkteingabe. Es gibt keine doppelte Gitterkonstanten-/Strichzahlangabe.
- Mikrowellen: zwei Spalte, idealisierter Kreisbogendetektor; Winkelbereich und Wellenlänge in mm. Keine zweite Spaltzahlauswahl oder irrelevante Schirmdistanz.
- Einzelspalt-Beugung und Hüllkurve unabhängig schaltbar. Bei N = 1 ohne Beugung ist die normierte Intensität konstant.
- Vergleich der historischen Spaltzahlen 2, 3, 4, 5, 10, 20 mit gemeinsamen Achsen. Schirmbild und Zeiger zeigen in diesem Modus die erste gewählte Spaltzahl (beschriftet).
- Messposition per Regler, Zahleneingabe oder Klick auf das Diagramm/Schirmbild. Zeigerpolygon der Spaltbeiträge, grüne Summe, rote Summe mit Einzelspalteinfluss. Hauptordnungen und ausgelöschte Ordnungen (×) können markiert werden.
- Eingabe der Messordnung *k*, optional »Ordnung wählen« als theoretische Referenz. Die Anzeige berechnet λ aus der gewählten Position; ein sinnvoller Messwert setzt ein erkennbares Hauptmaximum und eine von null verschiedene Ordnung voraus. Ausgelöschte Ordnungen liefern keinen Messwert.
- Deutsche Beschriftungen, MathText und Dezimalkomma; vollständige Standardwerte-Rücksetzung.
- Die Darstellung ist statisch, ohne physikalisch nicht benötigte Animation.

## Modell

Mit q = g·sin(α)/λ, δ = g·sin(α), α = arctan(x/a) beim ebenen Schirm, x = a·tan(α). Der Winkel ist direkt vorgegeben beim Kreisbogendetektor. Für N identische kohärente Spalte gilt I_N/I_N(0) = [sin(Nπq)/(N sin(πq))]². Bei ganzzahligem q ist der Grenzwert 1. Mit endlicher Breite wird der Faktor [sin(πb·sin(α)/λ)/(πb·sin(α)/λ)]² multipliziert. Die reelle Aperturamplitude kann ihr Vorzeichen ändern, was bei der roten Zeigersumme berücksichtigt wird. Die Nullstellen und die Hauptmaxima werden in der Abtastung explizit enthalten; die Intensität wird nicht nachträglich auf das Maximum des Ausschnitts normiert. Das farbige Schirmbild benutzt dieselbe x-Achse wie das Diagramm. Die sichtbare Farbe und Helligkeit sind schematisch; nicht sichtbare Wellenlängen und der Mikrowellendetektor werden in Graustufen dargestellt.

**Grenzen:** idealisiertes skalares kohärentes Fraunhofer-Modell. Kein Nahfeld/Fresnel, keine absolute Lichtstärke oder reale Sensor-/Farbkalibrierung. Bei großen Aperturen kann die Realisierung eine Fernfeldlinse erfordern. Die Zeiger sind normiert und zeigen das relative Phasenpolygon, keine reale Feldstärke. Die finite Anzeigeauflösung begrenzt die graphisch aufgelösten schmalsten Maxima; Maximalwert pro Bildschirmrasterbin verhindert deren rein pixelbedingtes Verschwinden. Extrem große Ausschnitte mit mehr als 300.001 nötigen Basis-Abtastpunkten werden abgewiesen; obere Spaltzahl 200, Winkel −89° bis +89°. Bei sehr vielen Hauptordnungen werden Einzelbeschriftungen aus Lesbarkeitsgründen nicht eingeblendet. Gitterspektren und spektrale Auflösung folgen separat.

## Start

`python mehrfachspalt.py` (Python 3, NumPy, Matplotlib, Pillow, Tkinter).

Prüfprogramme: `python tests/test_reference.py`, `python tests/test_gui.py` bei sichtbarer Tk-Sitzung, alternativ `bash tests/run_gui_tests.sh` mit Xvfb. Die Dokumentation der endgültigen Prüfungen steht in TESTBERICHT.md.

Der bisherige Matplotlib-Export bleibt über »Diagramm speichern« (PNG, PDF, SVG) verfügbar. Der Schirmausschnitt lässt sich über die beiden Bereichsgrenzen direkt verschieben oder vergrößern/verkleinern.

**Versionshinweis:** Neue Simulation IF03 mit N = 1–200 (ältere Version bis 2.000); IF04 mit N = 2–2.000. Historische URL und QR-Code bleiben per Wrapper erhalten; ältere Python-Datei unverändert. Browser-PDF-Export rasterbasiert statt Matplotlib-Vektor.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/03_mehrfachspalt/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/03_mehrfachspalt/mehrfachspalt.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/03_mehrfachspalt/mehrfachspalt.py)

Historische Adresse: [Mehrfachspalt im Portal](https://kn-rbg.github.io/Physik_Simulationen/simulationen/mehrfachspalt/index.html). Der [bisherige QR-Code](https://kn-rbg.github.io/Physik_Simulationen/assets/qr/mehrfachspalt.svg) behält sein Ziel; der [historische Python-Download](https://kn-rbg.github.io/Physik_Simulationen/downloads/python/mehrfachspalt/Mehrfachspalt_GUI.py) bleibt bytegleich. Die neue kanonische HTML-Version ist unter [IF03](https://kn-rbg.github.io/Physik_Interferenz/simulationen/03_mehrfachspalt/simulation.html) erreichbar.
