# IF05 – Testbericht Python-Prototyp

Python-SHA-256: b63cb63585a95e091d475e29eaf3f8dc0c8ea538967ebd43e365cdd56224c7b4

## Tatsächlich durchgeführt

- 9/9 Modelltests, u. a. Wegdifferenz auf der Achse, numerisch stabile Grenzfälle, Vorzeichenwechsel, Intensitätsgrenzen, Phasenumkehr, Ringhomogenität bei gleichen Armen.
- 1.575 unabhängige Geometrie-/Intensitätsfälle mit 60-stelliger Dezimalreferenz (Wellenlängen 380–780 nm, Schirmabstand 20–80 cm, Verschiebung ±120 µm bis 10⁻¹² m, Schirmradien 0–15 cm und fünf Bezugsphasen). Maximale absolute Wegabweichung 2,71 · 10⁻²⁰ m; normierte Intensitätsabweichung 4,26 · 10⁻¹³.
- 1.350 unabhängige Messzyklen-Fälle in beiden Bewegungsrichtungen und verschiedenen Bruchteilen zwischen Zyklen; rekonstruierte λ innerhalb 2 · 10⁻¹⁷ m. Zusätzlich Monotonie und Vorzeichenwechsel numerisch geprüft.
- 41/41 tatsächliche Tk-GUI-Prüfgruppen unter Linux/Xvfb. Modi, sämtliche Parameter, Regler, Eingabefelder, ungültige und geklammerte Werte, Messnullpunkt, zehn vollständige akustische Wegperioden und Laser-Zeitsteuerung, progressive Kurve, Start/Pause, automatische Endlage, Anfang/Startwerte und Ring-/Schnittmodell. Kompakte, normale und große PC-Ansicht (1000×660, 1336×738, 1600×900), sieben reale Screenshots visuell geprüft.
- Erster GUI-Test fand abgeschnittene Achsen/Schaltflächen und Rundungsfehler beim Fokuswechsel. Renderergröße an tatsächliche Tk-Pixel synchronisiert, Schaltflächenbreiten, kompakte Beschriftung sowie präzise Eingabesynchronisation korrigiert und erneut geprüft. Bei zeitintensiver GUI-Prüfung wurde auf reguläre Tk-Eventloop statt langem synchronem update-Aufruf umgestellt.

## Theoretische Prüfung

Lehrer-AB §7.8 (S. 7-21–24) verwendet zwei axiale virtuelle Quellen; exakt stabilisierte Wegdifferenz stimmt mit der euklidischen Abstandsformel überein. Zentral gilt δ₀ = 2Δs, somit λ/2 pro Zyklus. Gleiche kohärente Armamplituden, 50:50-Leistungsteilung und normierte Intensität berücksichtigt; keine realen Verluste. Gleiche Armlängen ergeben homogenes Ringbild; relative Bezugsphase legt hell/dunkel fest.

## Grenzen

Kein echter Ultraschall-/Laser-Versuch, kein nativer Windows-Test, kein Browser-Test (Python-Freigabe noch ausstehend). Sehr dichte Ringe sind auf realen Bildschirmen auflösungsbegrenzt; keine reale Leistungs-/Farbkalibrierung.

Empfohlener nächster Schritt: Persönliche Prüfung des Python-Prototyps.
