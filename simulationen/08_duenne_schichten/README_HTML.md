# IF08 – Interferenz an dünnen Schichten (HTML-Testversion)

Start: simulation.html in einem aktuellen Browser öffnen, auch ohne Internet. Keine externen Bibliotheken. Grundlage ist die persönlich freigegebene Python-Fassung SHA-256 cb26b98dfdc277fc6ff06824cfc08a17d2ab036ce1cba0a7adc1797c19a5feea.

Alle acht Parameter und drei Kohärenzmodi, vier Schirmmuster und zwei Lichtquellenarten erhalten. Skizze mit optischem Gangunterschied 2 n₁ d cos θ₁, Phasensprüngen, exemplarischen Teilstrahlen und direkter Grenzfläche bei d=0; Spektrum R/T sowie Dickenabhängigkeit; RGB-Farbkarte für Weißlicht und monochromatische Reflexion, Keil, Dickenringe und Neigungsringe. Exakter verlustfreier, s-polarisierter Fresnel-/Airy-Mehrstrahlansatz, inkohärenter Grenzfall, phänomenologische Überblendung bei endlicher Kohärenz. Wie in Python wird bei d=0 in jedem Kohärenzmodus die direkte Grenzfläche dargestellt. Numerische Farbquadratur 380…780 nm mit 0,5 nm Schrittweite und normiertem idealisiertem Farbmodell. Keine TIR innerhalb des Bedienbereichs, keine Dispersion, Absorption oder anisotrope Glimmeroptik; keine pauschale Hg-Linien-Verkürzungsbehauptung. Näheres im Python-README.

Browser-Canvas statt Matplotlib, zusätzlich kompakte Modellwerte links. Keine fachliche Abweichung festgestellt. Keine Animation in dieser stationären Simulation (entspricht Python).

Status: HTML-Testfassung, keine offizielle Veröffentlichung.
