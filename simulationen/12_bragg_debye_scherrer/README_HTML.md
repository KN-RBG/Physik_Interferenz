# IF12 – Bragg-Reflexion und Debye-Scherrer (HTML-Version)

**Stand:** Persönlich freigegebene Python-Grundlage SHA-256 `19e9bf6427a78a2340c83dc003b2d5baedbf8600c364d99b3a4548f7543ba42d` einschließlich nachträglich ergänzter Netzebenenabstand-Skizze. HTML-Version persönlich freigegeben und veröffentlicht am 23.12.2026.

Datei `simulation.html` lokal im Browser öffnen; keine externen Bibliotheken, Installation oder Netzwerkverbindung erforderlich.

## Inhalte

- **Netzebenenabstand:** Eigenes Gitterbild in beiden Modi unmittelbar unter dem d-Regler, drei parallele Atomlagen mit senkrechtem Doppelpfeil zwischen benachbarten Ebenen und aktuellem Abstand in pm. Gezeichneter Abstand proportional zu d (80–400 pm), Bragg-Strahlenskizze ebenfalls mit d synchronisiert.
- **Bragg-Reflexion:** Glanzwinkel θ zur Ebene, Detektorwinkel 2θ; δ = 2d sin θ. N gleiche kohärente Ebenenbeiträge, phasorielles Polygon, normierte Intensität mit regulärem sinc-Verhältnis auch an Hauptmaxima. mλ ≤ 2d als Bedingung; bei Gleichheit θ = 90° und Rückstreuung (2θ = 180°), m ≥ 1. N = 1 hat keine Interferenz. Zustandsabhängige Winkelkurve mit exakten theoretischen Spitzen und progressive Scan-Kurve; virtueller Messwert λ oder d nur am Hauptmaximum gültig.
- **Debye-Scherrer:** Drei illustrative Familienabstände d, d/√2, d/√3, ausschließlich erste Ordnung. Kegelmantel im Achsenschnitt und Winkelkarte mit Radius 2θ, keine falsche ebene Schirmabbildung. Für einen ebenen Schirm normal zur Einfallsachse gilt R/a = tan(2θ) ausschließlich für vorwärts gerichtete Strahlung (0° ≤ 2θ < 90°). Gleich hohe illustrative Gaußlinien (Standardabweichung 0,7°) sind keine realen materialabhängigen Intensitäten.
- Synchronisierte Slider und direkte Dezimalkomma-Eingaben, ganzzahlige Ordnung/Ebenen/Familie, Start/Pause, Anfang/Startwerte, Tempo (1 = 15°/s), theoretisches Maximum einstellen, sinnvolle Grenzwertbehandlung.

## Abweichungen und Grenzen

Responsive SVG/HTML statt Matplotlib/Tk, Legenden über den Diagrammen, explizite Winkeltick-Endpunkte 90°/180°. Normierte Intensitätswerte unter 10⁻¹⁴ werden in der Anzeige als null gerundet, um numerische Restfehler am theoretischen Minimum auszublenden; das Modell bleibt unverändert. Kein reales Röntgengerät, keine reale Strahlungsleistung, keine quantitativen Streufaktoren/Materialdaten; nur konzeptionelles kinematisches Modell.

Tests: [HTML-Testbericht](TESTBERICHT_HTML.md), [Protokoll](tests/html-tests.log). Reproduzieren: `python -m pip install playwright numpy matplotlib`, `python -m playwright install chromium`, `python tests/test_html.py` (optional CHROMIUM_EXECUTABLE, --html, --python, --output).

71/71 tatsächliche Offline-Chromium-Prüfgruppen bestanden. 20 Screenshots visuell geprüft. HTML SHA-256: d249116e59c500814a190183119afbdcbe666a54289d4055b987edfef41a39c6

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/12_bragg_debye_scherrer/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/12_bragg_debye_scherrer/bragg_debye_scherrer.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/12_bragg_debye_scherrer/bragg_debye_scherrer.py)
