# IF13 – Gangunterschied zweier Punktquellen

Geometrische Ergänzung zu IF01 „Interferenz im Raum“, Unterrichtsbezug Skript 7.1. Start: `python gangunterschied.py`. Benötigt Python 3, NumPy, Matplotlib, Tkinter.

## Bedienung und Lernziel

Zwei punktförmige Quellen S₁ und S₂ bei einem frei wählbaren Abstand d. Der Messpunkt P lässt sich durch Klick/Ziehen im Bild oder durch Eingabe der beiden Koordinaten verschieben. Die blaue durchgezogene Strecke ist s₁, die rote gestrichelte s₂. Bei axialen oder zusammenfallenden Wegen bleiben beide geometrisch korrekt am gleichen Ort. Die rote Linie überlagert die blaue gestrichelt, damit beide erkennbar bleiben.

- Rechts oben zeigen zwei maßstäbliche Wegbalken die Längen s₁ und s₂; der orange Doppelpfeil markiert die Differenz der Balkenenden. 
- Rechts unten zeigen der vorzeichenbehaftete Gangunterschied δ=s₂−s₁ und sein Betrag die Dreiecksungleichung |δ|≤d. Grüne äußere Halbgeraden markieren den geometrischen Grenzfall |δ|=d.
- Vier Schaltflächen setzen P auf die Mittelsenkrechte, zwischen beide Quellen, links außen oder rechts außen.
- Optional „Kreisbahn“: Radius und Winkel einstellen. Winkel 0° liegt auf der positiven x-Achse; zunehmende Winkel rotieren gegen den Uhrzeigersinn. Start/Pause und Tempo ermöglichen die Kreisfahrt (Tempo 1: ca. 4 s je Umlauf). Klick/Ziehen wechselt zurück zum freien Messpunkt. Bei ausreichend kleiner Kreisbahn wird der maximale Betrag unter Umständen nie erreicht, bei r≥d/2 an den beiden axialen Positionen dagegen genau.
- Startwerte setzen alle Parameter, den Versuchsmodus und die Animation zurück. Eingaben akzeptieren das Dezimalkomma oder einen Punkt und werden im zulässigen Bereich begrenzt. Nahe der x- bzw. y-Achse (Abstand <0,025 m) rastet der Mauspunkt auf der Achse ein; Zahlenwerte können weiterhin genau abseits der Achsen eingestellt werden.

## Exaktes geometrisches Modell

Quellen S₁=(−d/2,0), S₂=(+d/2,0), P=(x,y).

s₁=√((x+d/2)²+y²), s₂=√((x−d/2)²+y²).

δ=s₂−s₁=−2dx/(s₁+s₂), sofern s₁+s₂>0, andernfalls δ=0. Die rationalisierte Formel vermeidet unnötige Auslöschung bei fast gleich langen Wegen. Die umgekehrte Dreiecksungleichung liefert |δ|≤d. Für d>0 gilt Gleichheit genau auf den beiden äußeren Halbgeraden der Verbindungslinie einschließlich der Quellpunkte: links δ=+d, rechts δ=−d. Auf der Mittelsenkrechten ist δ=0. Zwischen den Quellen auf der x-Achse gilt δ=−2x. Bei d=0 fallen beide Quellen zusammen; δ=0 für jeden Messpunkt, auch direkt am Quellort. Es gibt dann keine ausgezeichnete äußere Halbgerade.

Die Simulation ist ausschließlich geometrisch. Sie enthält bewusst keine farbige Wellenkarte, Wellenlänge, Interferenzintensität, Fernfeldnäherung oder Schallausbreitungsmodell; diese Aspekte finden sich in den anderen Simulationen des Kapitels. Kreisfahrt bewegt den Messpunkt, nicht die Quellen. Gleichheitsklassifizierung anhand exakter Koordinaten und nicht gerundeter Anzeigewerte.

**Veröffentlicht:** Python- und HTML-Version persönlich freigegeben am 23.12.2026.

[HTML-Version öffnen](https://kn-rbg.github.io/Physik_Interferenz/simulationen/13_gangunterschied/simulation.html) · [Python-Download](https://raw.githubusercontent.com/KN-RBG/Physik_Interferenz/main/simulationen/13_gangunterschied/gangunterschied.py) · [Python auf Pages](https://kn-rbg.github.io/Physik_Interferenz/simulationen/13_gangunterschied/gangunterschied.py)
