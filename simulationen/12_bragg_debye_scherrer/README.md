# IF12 – Bragg-Reflexion und Debye-Scherrer

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026. Kursstufe JG1/JG2, Unterrichtsskript 7.14 (S. 7-37 bis 7-45, PDF S. 43–51). Der Abschnitt Röntgenspektrum wird in IF11 separat behandelt.

## Ausführung

`python bragg_debye_scherrer.py` mit Python 3, Tkinter, NumPy und Matplotlib (Pillow über Matplotlib für die MathText-Beschriftungen). Kein Netz, keine Zusatzdateien.

## Fachliches Modell

### Netzebenenabstand (beide Modi)

Direkt unter dem Regler für d zeigt ein eigenes Gitterbild drei parallele, durch Atompunkte markierte Netzebenen. Ein senkrechter Doppelpfeil zwischen zwei **benachbarten** Ebenen und die Zahl in pm machen deutlich, dass d der Abstand in Normalenrichtung und nicht der Abstand entlang einer Ebene ist. Die gezeichneten Abstände sind proportional zum eingestellten d (80–400 pm); die Bragg-Strahlenskizze ist ebenfalls synchronisiert. Die drei dargestellten Ebenen sind ein Gitterausschnitt, unabhängig davon, wie viele Ebenen N tatsächlich zur Zeigersumme beitragen. Im Pulvermodus ist d der Basisabstand d₁, aus dem die weiteren illustrativen Familienabstände folgen.

### 1 · Bragg-Reflexion

- Zwei repräsentative parallele Netzebenen zeigen im Modell die Strahlen, deren Reflexion und die geometrische Wegdifferenz δ = AB + BC = 2d sin θ. Der Glanzwinkel θ wird zur Netzebene gemessen; der Winkel zwischen einfallender und ausfallender Richtung am Detektor beträgt 2θ. Bei θ = 90° ergibt sich Rückstreuung (2θ = 180°). θ = 0° steht für die formale Vorwärtsrichtung, nicht für eine positive Beugungsordnung.
- N gleich starke und kohärente Ebenenbeiträge mit Phasenschritt Δφ = 2πδ/λ. Die komplexe Zeigersumme wird auf N·E₀ normiert; die normierte Intensität ist ihr Betragsquadrat, I/Imax = [sin(Nπq)/(N sin πq)]² mit q = δ/λ. Numerisch wird der periodisch reduzierte Wert u = q − nächstgelegene ganze Zahl und das Verhältnis sinc(Nu)/sinc(u) benutzt; keine Singularität an Hauptmaxima. Einzelzeiger werden als Vektorpolygon dargestellt.
- Ordnung m ist positiv ganzzahlig; mλ ≤ 2d ist die Bedingung für einen reellen Glanzwinkel. Theoretische Position θₘ = arcsin(mλ/(2d)); bei Gleichheit liegt sie am rückwärtigen Rand. N = 1 hat keine Interferenz, daher konstante normierte Intensität. Mit zunehmendem N werden Maxima in q schmaler; insbesondere in θ nahe 90° ist die Winkelabbildung nichtlinear.
- Winkel-Scan mit grauer theoretischer Vorschau, fortschreitender blauer Kurve, aktuellem Punkt und Linien der theoretischen Maximalwinkel. Fein abgetastete Kurve, ergänzt um exakte Maximalwinkel, damit schmale Spitzen nicht übersprungen werden.
- Virtuelle Messung: aus θ am Hauptmaximum und bekannter Ordnung m lassen sich λ = 2d sin θ/m bzw. d = mλ/(2 sin θ) ableiten. Die Anzeige am aktuellen Winkel ist eine algebraische Schätzung und nur bei richtig zugeordnetem Hauptmaximum physikalisch aussagekräftig. „Theoretisches Maximum einstellen“ stellt die berechnete Sollposition ein, kein unabhängiger Messbeleg.

### 2 · Debye-Scherrer

- Zufällig orientierte idealisierte Kristallite; beispielhaft drei Ebenenabstände d, d/√2, d/√3 und ausschließlich erste Ordnung. Jede mögliche Familie erzeugt einen Kegelmantel um die einfallende Achse mit halbem Öffnungswinkel 2θ (voller geometrischer Kegelöffnungswinkel 4θ). Der Achsenschnitt zeigt beide Kegelränder, auch rückwärtige Strahlen.
- Die Winkelkarte zeigt 2θ als Radius in Grad, nicht die tatsächliche Abbildung auf einem ebenen Schirm. 90° markiert die Trennung von Vorwärts- und Rückwärtsstreuung; auf einem ebenen Schirm im Abstand a vor dem Kristall gilt R/a = tan(2θ) ausschließlich für 0° ≤ 2θ < 90°. Hinter oder seitlich gerichtete Strahlen treffen diesen Schirm nicht.
- Pulver-Linienpositionen folgen der Bragg-Bedingung. Die jeweils gleich hohen, illustrativen Gaußlinien (Standardabweichung 0,7°) sind **keine quantitativ vorhergesagten Material- oder Linienintensitäten**. Die drei Familien sind didaktische Beispiele, keine Stoffidentifikation oder realistische Kristallstruktur. Wellenlänge und Abstände können so eingestellt werden, dass keine Linie beobachtbar ist.

## Bedienung

Synchronisierte Schieberegler und direkte Zahleneingaben mit Dezimalkomma, ganzzahlige Ebenenzahl/Familie/Ordnung, Begrenzung auf zulässige Bereiche. Start/Pause, Anfang, Startwerte, Wiedergabetempo (1 = 15°/s). Parameteränderungen zeichnen das Modell neu. Im Pulvermodus ist der Regler der Detektorwinkel 2θ, nicht der Glanzwinkel.

## Grenzen

Kinematisches kohärentes Lehrmodell identischer Ebenen, ohne Streufaktoren, Absorption, dynamische Beugung, reale Intensitäten, Orientierungsverteilung, reale Geräteauslegung oder Strahlenschutz-/Betriebseinstellungen. θ = 0 ist eine mathematische Vorwärtsrichtung. Keine reale Messung und kein reales Röntgengerät.

## Tests

`python bragg_debye_scherrer.py --test`, `python tests/test_reference.py`, `bash tests/run_gui_tests.sh` (Linux/Xvfb), alternativ `python tests/test_gui.py` auf sichtbarem Desktop. [Testbericht](TESTBERICHT.md), Testprotokolle und Screenshots unter tests/.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/12_bragg_debye_scherrer/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/12_bragg_debye_scherrer/bragg_debye_scherrer.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/12_bragg_debye_scherrer/bragg_debye_scherrer.py)
