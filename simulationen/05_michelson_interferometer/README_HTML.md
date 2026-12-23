# IF05 – Michelson-Interferometer (HTML-Version)

**Stand:** Persönlich freigegebene Python-Grundlage SHA-256 `b63cb63585a95e091d475e29eaf3f8dc0c8ea538967ebd43e365cdd56224c7b4`; HTML persönlich freigegeben und veröffentlicht am 23.12.2026.

`simulation.html` lokal im Browser öffnen; keine externen Bibliotheken, Installation oder Netzwerkverbindung erforderlich. Die beiden Python-Modi, Regler, direkte Eingaben, Start/Pause, Anfang/Startwerte und Messnullpunkt sind erhalten. SVG/Canvas ersetzen Matplotlib/Tk und passen sich der PC-Fenstergröße an.

- Ultraschall: c = 343 m/s, λ = 8,575 mm entspricht f = 40 kHz. δ₀ = 2Δs; N vollständige Zyklen relativ zum Messnullpunkt, λmess = 2|Δsₙ|/N am letzten vollständigen Zyklus; signed Rückwärtsbewegung korrekt berücksichtigt.
- Laser: exakte virtuelle Quellen bei endlichem Schirmabstand, δ(ρ) = 4aΔs / [√((a+Δs)²+ρ²) + √((a−Δs)²+ρ²)], stabil auch Δs ≪ a. Radialer Schnitt und Schirmbild nutzen dasselbe Modell, plus schematische Quellen und Abstände.
- I/Imax = cos²(πδ/λ + φ₀/2), gleiche kohärente Armamplituden. Idealer 50:50-Strahlteiler teilt die Leistung, nicht Feldamplitude. Andere Ausgänge nicht dargestellt.
- Tempo 1: ein Intensitätszyklus je Sekunde Bildschirmzeit, keine wirkliche optische/akustische Frequenz. Farbe ist illustrativ, keine spektrale Kalibrierung. Sehr dichte Ringe sind bildschirmbedingt nicht immer einzeln auflösbar.

Anpassung an HTML: Vektordiagramme und direkt sichtbares, dauerhaftes Canvas in der tatsächlichen Geräteauflösung (DPR); Legenden platzsparend oberhalb der Kurven; keine fachliche Modelländerung. Der Pfeil zurück zum zentralen Portal ist wie bei anderen Testversionen vorhanden, für die lokale Ausführung wird er nicht benötigt.

## Überarbeitung des Laser-Schirmbilds nach persönlicher Rückmeldung

Die bisherige 901×901-PNG-Erzeugung und wiederholte Einbettung per SVG-Bild wurde durch ein dauerhaftes sichtbares Canvas ersetzt. Seine interne Pixelgröße passt sich an Fenstergröße und Gerätepixeldichte an. Die exakte radiale Intensitätsfunktion bleibt unverändert. Die Anzeige mittelt die Intensität innerhalb eines physischen Bildpixels näherungsweise analytisch; ein isotroper, glatter Nyquist-Filter unterdrückt nur Strukturen mit zu kleinem Abstand für eine echte Bildschirmauflösung. So erscheinen bei normaler Ringdichte kontrastreiche konzentrische Ringe und bei extrem hoher Ringdichte keine falschen großflächigen Moiré-Muster. Der Hinweis unter dem Schirmbild nennt die Auflösungsgrenze. Ein kleinerer Schirmradius, längere Wellenlänge oder kleinere Spiegelverschiebung macht mehr Ringe sichtbar. Das radiale Intensitätsdiagramm und sämtliche Messformeln bleiben unverändert.

Siehe [HTML-Testbericht](TESTBERICHT_HTML.md) und [Modell-/Bedienprotokoll](tests/html-tests.log), [sichtbare Pixelprüfung](tests/ring-pixel-tests.log), [Vorher-Vergleich](tests/ring-baseline.log). Tests reproduzieren: `python -m pip install playwright numpy matplotlib`, `python -m playwright install chromium`, `python tests/test_html.py`, `python tests/test_ring_pixels.py` (optional CHROMIUM_EXECUTABLE, --html, --python, --output).

55/55 vollständige Offline-Chromium-Regressionsprüfgruppen und 213/213 zusätzliche Schirmbild-/DPI-/Pixel-/Resize-Prüfgruppen bestanden. 29 Vorher-/Nachher- und GUI-Screenshots visuell geprüft. HTML SHA-256: 41ac50926af1fc2ee77cf5a76bbf0dbedeca1a3410ce2eac4afb62a94b45c9eb

Vorher-Vergleich reproduzierbar mit einer lokal erhaltenen Datei der alten SHA d39ca3b81a1e303786618b074b0723cbc81d2fb1feae280f23edc055b481ef9f: `python tests/test_ring_pixels.py --html ALTE_DATEI.html --baseline`.

Die korrigierte Schirmdarstellung wurde am 23.12.2026 persönlich nachgeprüft und freigegeben. 268/268 Browser-Prüfgruppen (55 + 213) bestanden.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/05_michelson_interferometer/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/05_michelson_interferometer/michelson_interferometer.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/05_michelson_interferometer/michelson_interferometer.py)
