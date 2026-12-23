# IF08 – Interferenz an dünnen Schichten

Python-Prototyp zur persönlichen Prüfung, Unterrichtsbezug Skript 7.11 (S. 7–33). Start mit `python duenne_schichten.py`. Benötigt Python 3, NumPy, Matplotlib, Tkinter.

## Bedienung

- Schichtdicke, Brechungsindizes der drei Medien, Vakuumwellenlänge und Einfallswinkel einstellen. Die Skizze zeigt zwei reflektierte Teilstrahlen (blau/rot), Brechung und einen transmittierten Strahl (grün) exemplarisch, nicht sämtliche Mehrfachreflexionen und nicht maßstäblich.
- Spektrum und Dickenabhängigkeit zeigen die tatsächlich berechneten Anteile **R und T**. Rote Markierungen kennzeichnen den eingestellten Wert von λ bzw. d.
- Kohärenzmodus wechseln: kohärent, teilweise kohärent mit einstellbarer Kohärenzlänge L, vollständig inkohärent (Grenzfall). Das Kohärenzgewicht wird bei endlicher Kohärenz zusätzlich als gestrichelte Kurve gezeigt.
- Schirmmodus: homogene Schicht, Dickenkeil, konzentrische Dickenvariation oder Neigungsringe (gleiche Dicke, radial wachsender Einfallswinkel). Die Neigungsringe veranschaulichen Interferenz gleicher Neigung am Glimmerblatt. Farbkarte: monochromatische Reflexion oder weißes Licht (vereinfachte Farbwiedergabe).
- Startwerte setzen alle Bedienelemente zurück. Die Zahleneingaben akzeptieren Punkt oder Komma und werden begrenzt.

## Fachliches Modell

Volle verlustfreie Mehrstrahlinterferenz einer homogenen, isotropen, planparallelen Schicht; s-Polarisation, keine Absorption, keine Dispersion. Brechung: n₀ sin θ₀ = n₁ sin θ₁ = n₂ sin θ₂. Die Fresnel-Amplitudenreflexionskoeffizienten für s-polarisiertes E-Feld sind rᵢⱼ=(nᵢ cos θᵢ−nⱼ cos θⱼ)/(nᵢ cos θᵢ+nⱼ cos θⱼ). Ein negativer Koeffizient bedeutet π Phasensprung, ein positiver null; bei r=0 existiert kein entsprechender reflektierter Strahl. Maßgeblich für den relativen Phasenunterschied zweier reflektierter Teilstrahlen sind optischer Gangunterschied Δs_opt = 2 n₁ d cos θ₁ und die Differenz der Reflexionsphasensprünge. Bei d=0 verschwindet die Zwischenschicht; es bleibt die direkte Grenzfläche n₀/n₂.

Mit η=exp(2πi Δs_opt/λ) gilt r=(r₀₁+r₁₂η)/(1+r₀₁r₁₂η), R=|r|² und T=1−R. Alle Mehrfachreflexionen sind in der Airy-Summe enthalten, obwohl die Skizze nur zwei exemplarische reflektierte Strahlen zeigt. Die Skizze bei θ₀=0 versetzt überlagerte Reflexionspfeile zur Sichtbarkeit geringfügig horizontal.

Inkohärent werden die mehrfach reflektierten Intensitäten addiert: R_inc = R₀₁ + (1−R₀₁)² R₁₂/(1−R₀₁R₁₂). Endliche Kohärenz ist ein bewusst vereinfachtes **Mischmodell**: V=exp[−(Δs_opt/L)²], R=V R_coh+(1−V)R_inc, T=1−R. Dies modelliert den Übergang zwischen den exakten Grenzfällen und ist kein exaktes gegenseitiges Kohärenzmodell sämtlicher Mehrfachreflexionsordnungen. Bei d=0 gilt in jedem Modus die direkte Grenzfläche. Eine endliche spektrale Bandbreite wird im Weißlichtmodus zusätzlich durch unabhängige Integration des Reflexionsspektrums sichtbar; die frei einstellbare Kohärenzlänge ist ein zusätzlicher phänomenologischer Parameter, kein aus dieser Bandbreite exakt berechneter Wert.

## Grenzen

- Der Bedienbereich n₀≤1,5, n₁/n₂≥1, θ₀≤40° stellt sicher, dass alle drei Strahlen propagieren (n₀ sin 40°<1). Totalreflexion wird nicht simuliert.
- Das Modell ist s-polarisiert, nicht unpolarisiert. Qualitativ vergleichbar mit dünnen Schichten, aber kein anisotropes Glimmermodell.
- Farbkarte: gleichenergetisches Spektrum 380–780 nm in 0,5-nm-Schritten, angenäherte CIE-1931-Farbwertfunktionen, RGB-Umrechnung mit Weißabgleich und Gamutbegrenzung. Keine genaue Lampenspektral-, Bildschirm- oder Beobachterkalibrierung, monochromatische Farbe ebenfalls angenähert. Helligkeit relativ zum idealen Weiß, nicht pro Pixel normalisiert.
- Ringbilder idealisierte Parameterkarten, keine vollständige optische Abbildung, keine Linsen, räumlichen Kohärenz- oder Schirmabstandseffekte. Bei Neigungsringen wächst θ radial bis zum eingestellten Winkel, bei Dickenringen d quadratisch. Dicke der Variation kann über die maximal direkt einstellbare Dicke hinausgehen.
- Änderungen von Spektralprofil, temperaturabhängiger Linienbreite und Kohärenz können die Sichtbarkeit beeinflussen. Eine generelle Verkürzung der Hg-Wellenlängen durch Erwärmung wird nicht behauptet.

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/08_duenne_schichten/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/08_duenne_schichten/duenne_schichten.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/08_duenne_schichten/duenne_schichten.py)
