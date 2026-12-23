# IF01 – Interferenz im Raum (Python-Prototyp)

Unterrichtsbezug: Skript 7.1, Seiten 7-1 bis 7-3 (Wellenwanne, Interferenzhyperbeln, Lautsprecherexperiment). Python 3 mit Tkinter, NumPy und Matplotlib. Start: `python interferenz_im_raum.py`.

- Mit einem oder zwei kohärenten Sendern arbeiten, Abstand, Wellenlänge und Anfangsphase der Quelle 2 variieren.
- Die Modelle „Wellenwanne (idealisiert)“ und „Schall (idealisiert)“ verwenden gleich große Amplituden der Einzelwellen, ohne Abnahme mit dem Abstand. „Schall (mit Abnahme)“ modelliert gleich starke Sender, aber die örtliche Amplitude fällt wie 1/r. Ein erklärender Text steht direkt unter der Auswahl.
- Momentanbild: Blau ist negative momentane Auslenkung, Rot positive momentane Auslenkung und Weiß Nulllage, jeweils relativ zur Referenzamplitude. Die Farbe stellt **keine Intensität** dar. In der Amplitudenkarte wird dagegen der Betrag der resultierenden Schwingungsamplitude gezeigt (null bis zwei bzw. gesättigt). Eine beschriftete Farbskala erklärt beide Darstellungen.
- Momentanbild oder Amplitudenkarte auswählen; grüne Linien markieren Gleichphasigkeit, gestrichelte ockerfarbene Linien Gegenphasigkeit. Bei gleich großen Amplituden sind das Maxima bzw. vollständige Auslöschung.
- Messpunkt P per Klick/Ziehen oder Zahleneingabe verschieben. Die Zeiger zeigen die lokale Schwingung (Realteil), rotieren bei zunehmender Zeit gegen den Uhrzeigersinn und werden Spitze an Fuß addiert.
- „Mikrofon auf Strecke AB“ beschränkt P auf die eingezeichnete Strecke. Ein Klick/Ziehen im Wellenbild ändert seine Position entlang AB. Das frühere separate Intensitätsdiagramm wurde auf Nutzerwunsch entfernt. Das Schallmodell mit Amplitudenabnahme bleibt vorhanden; Minima brauchen dann nicht vollkommen null zu sein.
- Start/Pause, Anfang (Zeit zurücksetzen), Startwerte (gesamter Versuch). Zeitachse in Perioden; Tempo 1 bedeutet ungefähr 4 Sekunden Wiedergabe je Periode.

## Modell

Für Senderabstand d gilt s₁ = √((x+d/2)²+y²), s₂ = √((x−d/2)²+y²), Δs=s₂−s₁ und Δφ=φ₂−2πΔs/λ. Die komplexen Zeiger sind Aⱼ exp(i(2πt/T+φⱼ−2πsⱼ/λ)), φ₁=0. I/I₀ = |Z₁+Z₂|² mit der Normierung I₀ für Einheitsamplitude (im 1/r-Modus bei 1 m). Maxima bei Δφ=2πk, Minima bei Δφ=(2k+1)π, stets |Δs|≤d. Bei |Δs|=d>0 degeneriert eine Hyperbel zum axialen Halbstrahl, bei Δs=0 entsteht die Mittelsenkrechte. Bei d=0 ist der Phasenunterschied ortsunabhängig; keine Hyperbellinien. Die Linienzahl berücksichtigt auch die axialen Halbstrahlen bei exakten Grenzwerten, unabhängig davon, ob die reale Versuchsanordnung diese beobachtbar macht.

Stetige, monochromatische, bereits eingeschwungene Wellen; keine Einschaltfront, Reflexionen, Dämpfung oder Dispersion. Für gleich große Amplituden idealisierter didaktischer Grenzfall; 1/r approximiert kugelförmige Schallausbreitung im freien Raum, nicht die Wellenwanne. Im 1/r-Modus ist der Nahbereich r<0,15 m ausgeblendet und am Messpunkt ggf. nicht definiert. Farbskala des Momentanbildes bei −2…2 und der Amplitudenkarte bei 0…2 fest (größere 1/r-Werte farblich gesättigt). I/I₀ ist eine theoretische relative Intensitätsbeziehung, nicht im Momentanbild dargestellt und kein logarithmischer Schalldruckpegel. Die Zeitkurven werden bei Parameter-/Ortsänderungen für den neuen Messpunkt neu bestimmt, keine historische Aufzeichnung.

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/01_interferenz_im_raum/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/01_interferenz_im_raum/interferenz_im_raum.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/01_interferenz_im_raum/interferenz_im_raum.py)
