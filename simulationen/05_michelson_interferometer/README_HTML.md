# IF05 – Michelson-Interferometer (HTML-Testversion)

**Stand:** Persönlich freigegebene Python-Grundlage SHA-256 `b63cb63585a95e091d475e29eaf3f8dc0c8ea538967ebd43e365cdd56224c7b4`; HTML zur persönlichen Prüfung, noch nicht offiziell veröffentlicht.

`simulation.html` lokal im Browser öffnen; keine externen Bibliotheken, Installation oder Netzwerkverbindung erforderlich. Die beiden Python-Modi, Regler, direkte Eingaben, Start/Pause, Anfang/Startwerte und Messnullpunkt sind erhalten. SVG/Canvas ersetzen Matplotlib/Tk und passen sich der PC-Fenstergröße an.

- Ultraschall: c = 343 m/s, λ = 8,575 mm entspricht f = 40 kHz. δ₀ = 2Δs; N vollständige Zyklen relativ zum Messnullpunkt, λmess = 2|Δsₙ|/N am letzten vollständigen Zyklus; signed Rückwärtsbewegung korrekt berücksichtigt.
- Laser: exakte virtuelle Quellen bei endlichem Schirmabstand, δ(ρ) = 4aΔs / [√((a+Δs)²+ρ²) + √((a−Δs)²+ρ²)], stabil auch Δs ≪ a. Radialer Schnitt und Schirmbild nutzen dasselbe Modell, plus schematische Quellen und Abstände.
- I/Imax = cos²(πδ/λ + φ₀/2), gleiche kohärente Armamplituden. Idealer 50:50-Strahlteiler teilt die Leistung, nicht Feldamplitude. Andere Ausgänge nicht dargestellt.
- Tempo 1: ein Intensitätszyklus je Sekunde Bildschirmzeit, keine wirkliche optische/akustische Frequenz. Farbe ist illustrativ, keine spektrale Kalibrierung. Sehr dichte Ringe sind bildschirmbedingt nicht immer einzeln auflösbar.

Anpassung an HTML: Vektordiagramme und hochaufgelöstes 901×901-Raster im Browser; Legenden platzsparend oberhalb der Kurven; keine fachliche Modelländerung. Der Pfeil zurück zum zentralen Portal ist wie bei anderen Testversionen vorhanden, für die lokale Ausführung wird er nicht benötigt.

Siehe [HTML-Testbericht](TESTBERICHT_HTML.md) und [Protokoll](tests/html-tests.log). Tests reproduzieren: `python -m pip install playwright numpy matplotlib`, `python -m playwright install chromium`, `python tests/test_html.py` (optional CHROMIUM_EXECUTABLE, --html, --python, --output).

55/55 tatsächliche Offline-Chromium-Prüfgruppen bestanden. 15 Screenshots visuell geprüft. HTML SHA-256: d39ca3b81a1e303786618b074b0723cbc81d2fb1feae280f23edc055b481ef9f
