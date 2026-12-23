# IF05 – HTML-Testbericht: Michelson-Interferometer

HTML SHA-256: d39ca3b81a1e303786618b074b0723cbc81d2fb1feae280f23edc055b481ef9f

## Tatsächlich durchgeführt

- 55/55 tatsächliche Offline-Chromium-Prüfgruppen bestanden. Python-SHA unverändert b63cb63585a95e091d475e29eaf3f8dc0c8ea538967ebd43e365cdd56224c7b4.
- 1.575 unabhängige 60-stellige Dezimal-Geometrie-/Intensitätsfälle und direkte Python-Parität, inkl. gleichen Armen, Vorzeichenwechsel und Δs bis 10⁻¹² m. Maximale absolute Wegabweichung 5,42 · 10⁻²⁰ m, normierte Intensitätsabweichung 4,02 · 10⁻¹³ zur unabhängigen Referenz bzw. 3,56 · 10⁻¹³ zur Python-Version.
- 1.350 vorwärts/rückwärts gerichtete Messzyklen-Fälle unabhängig und gegen Python geprüft, inklusive Bruchteilen und Wellenlängenrekonstruktion.
- Reale Interaktionen: beide Modi, zehn vollständige Zyklen, virtuelle λ-Messung, Messnullpunkt, Phase, Slider per Maus/Tastatur, direkte Dezimalkomma-Eingaben, ungültige Werte, Begrenzung, Start/Pause/Anfang/Startwerte, automatische Endlage, Ring-Raster (homogen hell/dunkel), radiales Diagramm, Umpolung der virtuellen Quellen und extreme Ringparameter, Laser-Zeitsteuerung.
- Layout: 1024×768 DPR 1/2, 1366×768 DPR 1/1,25, 1920×1080/1, 1280×720/1,5, zusätzlich 390×844/2. Kein horizontaler Überlauf, PC-Ansichten vollständig. Alle 15 finalen Screenshots visuell geprüft..
- Eine visuelle Zwischenprüfung entdeckte, dass beim Moduswechsel mit fokussiertem Eingabefeld ein alter Focusout-Handler den neuen Zustand verändern konnte; Aufbau-/Elementidentitätsprüfung korrigiert und explizit in allen Bildschirmgrößen erneut geprüft. Legenden an tatsächliche Marker angepasst. Keine externen Anfragen oder JS-Laufzeitfehler in finalem Test.

## Theoretische Prüfung und Abweichungen

Exakte stabilisierte euklidische Wegdifferenz, normierte Intensität und Messzyklen entsprechen Python. HTML verwendet SVG und ein 901×901 Canvas-Bild; Kurvendarstellung und Layoutraster differieren geringfügig vom Python-Fenster. Keine fachliche Modellabweichung. Keine realen Verluste/Kohärenzlänge, keine kalibrierte Farbe oder absolute Intensität. Kein nativer Windows-, Firefox- oder Safari-Test; Chromium/Linux tatsächlich offline. Kein QR-/Portal-/Live-Deployment.

Empfohlener nächster Schritt: Persönliche Prüfung der HTML-Testversion.
