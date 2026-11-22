"""Texte, die App und README gemeinsam führen (ein Test vergleicht beide Fassungen)."""

ASSUMPTIONS_MARKDOWN = """
- **Erträge, Vorfrucht-Faktoren und Überangebot sind Annahmen:** Basiserträge 10 / 12 / 8 / 7 / 6 / 5 / 0 (Kohl, Nachtschatten, Kürbis, Wurzelgemüse, Zwiebel, Hülsenfrucht, Gründüngung) in erfundenen Einheiten; Starkzehrer nach Starkzehrer 0,8, nach Mittelzehrer 0,95, nach Hülsenfrucht 1,2, nach Gründüngung 1,3; Mittelzehrer nach Starkzehrer 0,95, nach Mittelzehrer 1,0, nach Hülsenfrucht 1,1, nach Gründüngung 1,15; alle übrigen Faktoren sind 1,0 (Hülsenfrucht und Gründüngung hängen nicht von der Vorfrucht ab). Die Stärke der Vorfrucht-Wirkung skaliert den Abstand zu 1: Faktor = 1 + Stärke · (Grundfaktor − 1). Zuordnung: Kohl, Nachtschatten und Kürbis sind Starkzehrer, Wurzelgemüse und Zwiebel Mittelzehrer, Hülsenfrucht und Gründüngung Nährstoffgeber. Jedes weitere Beet derselben Familie im selben Jahr kostet den halben Basisertrag. Vor dem ersten Jahr stand nichts (keine Vorfrucht, keine Anbaupause aus früheren Jahren). Das Merkblatt nennt dazu keine Zahlen.
- **Anbaupausen nach einem Merkblatt, nicht nach eigener Messung:** „Fruchtfolgen im Gemüsebau“ (Südtiroler Bauernbund, Wissensstand Oktober 2022): Kreuzblütler 4 bis 5 Jahre, Nachtschatten 4, Kürbisgewächse 4 bis 5, Doldenblütler (Möhre) 4 bis 5, Lauchgewächse 4, Schmetterlingsblütler 3 bis 4. Eine Anbaupause von 4 Jahren heißt hier: mindestens vier Jahre ohne dieselbe Familie auf dem Beet, sie darf frühestens im fünften Jahr danach zurückkehren. Die Demo nimmt als Voreinstellung das untere Ende der Spannen (Kohl 4, Nachtschatten 4, Kürbis 4, Wurzelgemüse 4, Zwiebel 4, Hülsenfrucht 3) und bietet das obere Ende zur Wahl; die Kohl-Pause ist ein eigener Regler, weil Suchtreffer für Kohl drei bis sechs Jahre nennen (nicht im Original geprüft); der Regler reicht bis sieben Jahre, um eine sehr lange Pause zu zeigen. Die Einteilung in Stark-, Mittel- und Schwachzehrer folgt demselben Merkblatt (Zwiebel zählt dort als Mittelzehrer; die Zuordnung der übrigen Familien ist hier eine Annahme). Doldenblütler (Möhre) sind mit Wurzelgemüse, Lauchgewächse mit Zwiebel gleichgesetzt, eine Vereinfachung. Die Pausen sind im Modell hart; sie ersetzen ein Krankheitsmodell.
- **Die gängige Fünfjahresfolge ist eine Annahme:** Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht (zwei Starkzehrer, zwei Mittelzehrer, eine Hülsenfrucht), die verbreitete Vierfelder-Gartenregel (Nachtschatten, Kohl, Wurzelgemüse, Hülsenfrucht) um ein Feld verlängert, weil bei Pausen von vier Jahren keine Folge unter fünf Jahren zulässig ist. Das Merkblatt zeigt eine andere Beispielfolge über fünf Jahre (Blumenkohl, Zwiebel, Salat, Spinat, Gründüngung), die sich mit den sieben Optionen nicht abbilden lässt (Salat und Spinat fehlen); mit Wurzelgemüse und Hülsenfrucht an deren Stelle läge sie bei 4 Beeten 28,3 % unter dem Optimum, weil Gründüngung keinen Ertrag bringt.
- **Nicht modelliert:** Boden- und Krankheitsdruck über die Pause hinaus, Ausfälle und Wetter, Beetgrößen, Zwischenfrüchte außer Gründüngung, Mischkultur, Absatzpreise. Jede Familie hat einen Ertragswert.
- **Der Dauerzyklus nach Karp gilt für ein Einzelbeet** (unendlich lange Folge); die Kopplung der Beete über das Überangebot rechnet nur das Programm über die gewählten Jahre. Gezeigt wird der kürzeste Zyklus mit dem größten mittleren Ertrag; seine Länge hängt an den Annahmen (bei den Reglerwerten der App fünf bis 75 Jahre) und ist kein Gartengesetz.
- **Das Programm kann am Zeitlimit enden** (bei vielen Beeten und Jahren, auch am Rand der Regler, etwa sechs Beete und 24 Jahre): dann ist der „Optimum“-Wert die beste gefundene Lösung, die App nennt die Lücke zur Schranke. Das vorgerechnete Raster gilt für zwölf Jahre, die Pausen des unteren Endes und die genannten Überangebote.
- **Keine Anbauempfehlung** für einen bestimmten Garten. Die Regeln sind Rechenverfahren im Modell.
"""

MATH_NOTE = (
    "Gründüngung hat keine Anbaupause und keinen Ertrag. Im ersten Jahr wirkt keine Vorfrucht ($m=1$), und vor dem ersten Jahr stand nichts: auch die Anbaupause bindet dort nicht. "
    "Die Fluss-Gleichungen gelten für $t\\ge 2$ (im Jahr 1 gilt nur die erste Gleichung), die Fenster der Anbaupause werden am letzten Jahr abgeschnitten; $z$ braucht keine obere Schranke. "
    "Die Zahlenwerte von $r_f$, $p_f$, $m_{q,f}$ und $\\sigma$ (Überangebot) stehen im Expander „Annahmen“ und in der README; $c_f=\\sigma r_f$. "
    "Der letzte Ausdruck ist die Formel von Karp für den größten mittleren Ertrag eines Zyklus im Zustandsgraphen "
    "eines Einzelbeetes (Zustand = letzte Familie und die Jahre seit dem letzten Stand jeder Familie, nach oben auf Pause + 1 begrenzt, $n$ = Zahl der Zustände; "
    "Kantengewicht $r_f m_{q,f}$; $D_0(v)=0$ für alle Zustände, $D_k(v)=-\\infty$, wenn kein Weg mit $k$ Kanten in $v$ endet); "
    "er liefert den Dauerertrag je Jahr einer unendlich langen Folge. Die Formel liefert den Wert; den kürzesten Zyklus mit diesem Mittel findet die Demo danach über Potentiale und Breitensuche."
)

METHODS_MARKDOWN = """
| Strategie | Regel | Parameter |
|---|---|---|
| Gier | Greedy-Heuristik: Jahr für Jahr, Beet für Beet das Gemüse mit dem größten Zugewinn (Ertrag mit Vorfrucht minus Überangebot), das die Anbaupause einhält | keiner |
| Gängige Fünfjahresfolge | Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht, Beet $b$ um $b$ Jahre verschoben | keiner (nur zulässig, wenn alle Pausen höchstens vier Jahre sind) |
| Beste feste Folge | alle Folgen ohne Wiederholung der Länge $L$ (3 bis 7) aufgezählt, Anbaupause geprüft (bei Pausen von vier Jahren bleiben die Längen ab fünf), über alle Beete und Jahre bewertet; Beete um je ein Jahr verschoben | Länge $L$: die Tabelle zeigt die beste Länge |
| Rollierend | $h$ Jahre vorausplanen (exakt, mit Vorfrucht und Anbaupause-Vorgeschichte), nur das erste Jahr festschreiben | Horizont $h$ (Regler) |
| Optimum | gemischt-ganzzahliges Programm über alle Beete und Jahre (HiGHS), mit Zeitlimit; bei Zeitlimit die beste gefundene Lösung und die Lücke | Zeitlimit |
| Dauerzyklus (Einzelbeet) | größter mittlerer Ertrag eines Zyklus nach Karp (gezeigt wird der kürzeste Zyklus mit diesem Mittel), Gegenprobe durch Aufzählung zyklischer Folgen bis Länge 7 | keiner |

Alle Strategien bewerten denselben Garten mit derselben Ertragsfunktion; die Pläne werden von einem unabhängigen Prüfer auf die Anbaupause kontrolliert.
"""
