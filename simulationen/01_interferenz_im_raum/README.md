# IF01 – Interferenz im Raum (Python-Prototyp)

Unterrichtsbezug: Skript 7.1, Seiten 7-1 bis 7-3 (Wellenwanne, Interferenzhyperbeln, Lautsprecherexperiment). Python 3 mit Tkinter, NumPy und Matplotlib. Start: `python interferenz_im_raum.py`.

- Mit einem oder zwei kohärenten Sendern arbeiten, Abstand, Wellenlänge und Anfangsphase der Quelle 2 variieren.
- Momentanbild oder Amplitudenkarte auswählen; grüne Linien markieren Gleichphasigkeit, gestrichelte ockerfarbene Linien Gegenphasigkeit. Bei gleich großen Amplituden sind das Maxima bzw. vollständige Auslöschung.
- Messpunkt P per Klick/Ziehen oder Zahleneingabe verschieben. Die Zeiger zeigen die lokale Schwingung (Realteil), rotieren bei zunehmender Zeit gegen den Uhrzeigersinn und werden Spitze an Fuß addiert.
- Ein Klick im Intensitätsdiagramm setzt das Mikrofon auf AB. Optionales Schallmodell mit Amplitudenabnahme 1/r; Minima brauchen dann nicht dunkel bzw. vollkommen null zu sein.
- Start/Pause, Anfang (Zeit zurücksetzen), Startwerte (gesamter Versuch). Zeitachse in Perioden; Tempo 1 bedeutet ungefähr 4 Sekunden Wiedergabe je Periode.

## Modell

Für Senderabstand d gilt s₁ = √((x+d/2)²+y²), s₂ = √((x−d/2)²+y²), Δs=s₂−s₁ und Δφ=φ₂−2πΔs/λ. Die komplexen Zeiger sind Aⱼ exp(i(2πt/T+φⱼ−2πsⱼ/λ)), φ₁=0. I/I₀ = |Z₁+Z₂|² mit der Normierung I₀ für Einheitsamplitude (im 1/r-Modus bei 1 m). Maxima bei Δφ=2πk, Minima bei Δφ=(2k+1)π, stets |Δs|≤d. Bei |Δs|=d>0 degeneriert eine Hyperbel zum axialen Halbstrahl, bei Δs=0 entsteht die Mittelsenkrechte. Bei d=0 ist der Phasenunterschied ortsunabhängig; keine Hyperbellinien. Die Linienzahl berücksichtigt auch die axialen Halbstrahlen bei exakten Grenzwerten, unabhängig davon, ob die reale Versuchsanordnung diese beobachtbar macht.

Stetige, monochromatische, bereits eingeschwungene Wellen; keine Einschaltfront, Reflexionen, Dämpfung oder Dispersion. Für gleich große Amplituden idealisierter didaktischer Grenzfall; 1/r approximiert kugelförmige Schallausbreitung im freien Raum, nicht die Wellenwanne. Im 1/r-Modus ist der Nahbereich r<0,15 m ausgeblendet und am Messpunkt ggf. nicht definiert. Farbskala des Momentanbildes bei −2…2 und der Amplitudenkarte bei 0…2 fest (größere 1/r-Werte farblich gesättigt). Intensität ist relativ und nicht logarithmischer Schalldruckpegel. Die Zeitkurven werden bei Parameter-/Ortsänderungen für den neuen Messpunkt neu bestimmt, keine historische Aufzeichnung.

Status: Python-Testfassung, keine HTML- oder Veröffentlichungsfreigabe.
