# Fruchtfolge im Gemüsegarten: Reihenfolge, Beetzahl und die Gier – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-fruchtfolge-garten-demo.streamlit.app/)**

Fall-Demo für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (`demos.html`). Ein Gemüsegarten mit 2 bis 6 gleichen Beeten und 6 bis 24 Jahren Planungszeit; je Beet und Jahr stehen sieben Optionen zur Wahl (Kohl, Nachtschatten, Kürbis, Wurzelgemüse, Zwiebel, Hülsenfrucht, Gründüngung). Dieselbe Familie darf erst nach einer **Anbaupause** auf dasselbe Beet zurück, die **Vorfrucht** verändert den Ertrag der nächsten Kultur, und ein weiteres Beet derselben Familie im selben Jahr bringt weniger (**Überangebot**). Verglichen werden **Gier** (jedes Jahr und Beet das beste zulässige Gemüse), **feste Folgen** (die gängige Fünfjahresfolge und die beste feste Folge je Länge), eine **rollierende** Strategie (Rolling Horizon: wenige Jahre vorausplanen) und das **Optimum** (gemischt-ganzzahliges Programm). Für ein einzelnes Beet rechnet die Demo außerdem den **Dauerzyklus** (Zyklus mit dem größten mittleren Ertrag, Karp) und ein vorgerechnetes **Raster Beetzahl × Vorfrucht-Stärke**. Ein Tab „Von Hand“ rechnet eine Mini-Instanz in exakten Brüchen.

Erträge, Vorfrucht-Faktoren und Überangebot sind **Annahmen**; die Anbaupausen folgen einem Merkblatt. Die Demo zeigt, was bei diesen Annahmen passiert, und gibt keine Anbauempfehlung.

## Warum dieses Problem

Eine Fruchtfolge ist eine Folge mit Gedächtnis: was heute auf dem Beet steht, sperrt die Familie für Jahre und verändert, was danach gut wächst. Wer jedes Jahr das Beste wählt, plant ohne diese Zukunft. **Kernfrage:** Wie viel verliert die Gier, wie wichtig ist die Reihenfolge einer festen Folge, und passt die Beetzahl zur Folgenlänge?

## Modell

Plan = Familie je Beet und Jahr. Ertrag = Summe Basisertrag × Vorfrucht-Faktor (im ersten Jahr ohne Vorfrucht-Wirkung) minus Überangebot (jedes weitere Beet derselben Familie im selben Jahr kostet den Anteil „Überangebot“ des Basisertrags). Anbaupause: dieselbe Familie erst nach so vielen Jahren ohne sie wieder auf demselben Beet (hart, Gründüngung ausgenommen; bei vier Jahren Pause frühestens im fünften Jahr danach). Vorfrucht-Faktoren nach Zehrertyp (Stark-, Mittel- und Schwachzehrer; Hülsenfrucht und Gründüngung als Nährstoffgeber), skaliert mit der Stärke der Vorfrucht-Wirkung. Alle Formeln stehen im 📐-Expander der App (vollständiges Modell). Kern: `ffg_model.py`, `ffg_opt.py`, `ffg_strategies.py`, `ffg_cycle.py`.

## Methodik

Alle Strategien bewerten denselben Garten mit derselben Ertragsfunktion; die Pläne prüft ein unabhängiger Prüfer auf die Anbaupause. **Gier** (Greedy-Heuristik): Beet für Beet das Gemüse mit dem größten Zugewinn. **Feste Folgen:** die gängige Fünfjahresfolge (Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht, eine Annahme) und die beste feste Folge je Länge 3 bis 7 (alle Folgen ohne Wiederholung aufgezählt, Beete um je ein Jahr verschoben). **Rollierend:** *h* Jahre exakt vorausplanen (mit Vorfrucht und Anbaupause-Vorgeschichte), das erste Jahr festschreiben. **Optimum:** HiGHS über scipy mit Zeitlimit; bei Zeitlimit die beste gefundene Lösung und die Lücke. **Dauerzyklus:** größter mittlerer Zyklusertrag nach Karp auf dem Zustandsgraphen eines Beetes (Zustand = letzte Familie und Alter jeder Familie, nur erreichbare Zustände); gezeigt wird der kürzeste Zyklus mit diesem Mittel (Potentiale und Breitensuche auf den Kanten, die auf einem Zyklus mit größtem Mittel liegen), Gegenprobe durch Aufzählung zyklischer Folgen bis Länge 7 und durch die exakte DP über lange Horizonte. Das Raster (`data/raster.csv`, `python ffg_grid.py`, einige Minuten) rechnet 29 Zellen vor.

## Befunde (gemessen, keine Behauptungen)

Ertrag in erfundenen Einheiten. Standardgarten: 4 Beete, 12 Jahre, Stärke 1, Überangebot 0,5, Anbaupausen am unteren Ende des Merkblatts (Kohl 4, Nachtschatten 4, Kürbis 4, Wurzelgemüse 4, Zwiebel 4, Hülsenfrucht 3 Jahre ohne dieselbe Familie). Prozentwerte: Abstand zum Optimum (negativ = schlechter). Die Zahlen der Tabelle prüft `tests/test_claims.py` (neu gerechnet als Band, das Raster exakt gelesen); Laufzeiten und Lücken am Zeitlimit stehen nur im Text. Im Raster erreichte eine Zelle (6 Beete, Stärke 1,5) das Zeitlimit; ihr „Optimum“ ist die beste gefundene Lösung.

| Frage | Befund |
|---|---|
| Wie viel verliert die Gier? (Standardgarten) | 369,35 gegen Optimum 406,55: −9,2 % |
| Gängige Fünfjahresfolge, beste feste Folge | gängige Folge 381,05 (−6,3 %); beste feste Folge hat fünf Jahre (Hülsenfrucht, Nachtschatten, Wurzelgemüse, Kohl, Kürbis) mit 406,55, das ist das Optimum (0,0 %); die beste Sechsjahresfolge −3,5 %, die beste Siebenjahresfolge −8,6 %; Folgen unter fünf Jahren sind wegen der Pausen unzulässig |
| Rollierend (4 Beete) | Horizont 1 Jahr −9,2 % (wie die Gier), 2 Jahre −0,9 %, 3 Jahre −1,3 %, 4 Jahre −2,3 %, 5 Jahre −1,6 %, 6 Jahre −1,4 %: ab zwei Jahren nahe am Optimum, aber nicht stetig besser |
| Dauerzyklus eines Beetes (Standard) | 8,39 Ertrag je Jahr mit fünf Jahren (Kohl, Hülsenfrucht, Nachtschatten, Kürbis, Wurzelgemüse); gängige Folge 8,01 (−4,5 %); beste zyklische Folge der Länge 5 / 6 / 7: 8,390 / 8,142 / 7,557; unter fünf Jahren höchstens 1,25 (eine Hülsenfrucht und drei Jahre Gründüngung); die beste feste Folge und der Dauerzyklus sind verschiedene Reihenfolgen der fünf Familien mit demselben Mittel |
| Gegenprobe DP über lange Horizonte (ein Beet, Standardannahmen) | optimaler Ertrag je Jahr 8,504 (24 Jahre), 8,428 (96), 8,394 (480): nähert sich von oben dem Dauerertrag |
| Länge des Dauerzyklus bei anderen Reglerwerten | kürzester Zyklus mit größtem Mittel, unteres Ende der Pausen, Stärke 1: fünf Jahre bei Kohl-Pause 3 und 4, 15 bei Kohl 5 und 6, zehn bei Kohl 7; über alle Reglerwerte (Stärke 0 bis 2 in Viertelschritten, beide Pausen-Auswahlen, Kohl 3 bis 7) kürzestens fünf Jahre, längstens 75 (oberes Ende, Kohl 7, Stärke 0,25; Mittel 7,6223) |
| Gier je Stärke der Vorfrucht-Wirkung (0 / 0,5 / 1 / 1,5 / 2) | bei 4 Beeten −3,12 / −4,87 / −9,15 / −14,20 / −19,06 %; über 2 bis 6 Beete −0,93 bis −7,75 / −0,34 bis −9,64 / −4,36 bis −12,70 / −9,12 bis −16,65 / −19,05 bis −21,01 %; ohne Vorfrucht-Wirkung (und bei Überangebot 0,5) verliert die Gier also bis zu 7,75 %, hier allein durch Anbaupausen und Überangebot |
| Gängige Folge je Stärke (4 Beete) | −8,15 / −6,08 / −6,27 / −7,36 / −11,55 % |
| Beetzahl gegen Folgenlänge (Stärke 1) | beste feste Folge hat bei 2 bis 5 Beeten fünf Jahre, bei 6 Beeten sechs (in jeder Stärke ebenso); sie liegt bei 2 bis 6 Beeten und Überangebot 0,5 in jeder Stärke höchstens 1,65 % unter dem Optimum (die Zelle mit 6 Beeten und Stärke 1,5 hat das Zeitlimit erreicht, ihr Abstand ist einer zur besten gefundenen Lösung) |
| Falsche Länge (Stärke 1) | feste Fünfjahresfolge bei 6 Beeten −4,97 %; feste Sechs- / Siebenjahresfolge bei 4 Beeten −3,49 / −8,56 % |
| Überangebot 0 und 1,0 (Stärke 1) | ohne Überangebot bei 4 / 5 Beeten: Gier −5,37 / −5,37 %, beste feste Fünfjahresfolge −2,55 / −3,46 %, gängige Folge −8,66 / −7,85 %; mit 1,0 bei 4 Beeten: Optimum 406,55 wie bei 0,5, Gier −10,48 %, beste feste Folge 0,0 %; mit 1,0 bei 5 Beeten: Gier −15,36 %, gängige Folge −4,78 %, feste Fünfjahresfolge −0,24 % |
| Anbaupausen am oberen Ende des Merkblatts (Kohl 5, Nachtschatten 4, Kürbis 5, Wurzelgemüse 5, Zwiebel 4, Hülsenfrucht 4) | 4 Beete, 12 Jahre: Optimum 401,05, Gier −12,3 %, beste feste Folge sechs Jahre (Wurzelgemüse, Kohl, Zwiebel, Kürbis, Hülsenfrucht, Nachtschatten) −2,2 %, Siebenjahresfolge −7,3 %; die gängige Fünfjahresfolge ist nicht mehr zulässig; Dauerzyklus 8,1625 mit 20 Jahren |
| Kohl-Pause 7 Jahre (übrige Pausen am unteren Ende) | Dauerertrag 8,16 mit zehn Jahren |
| Merkblatt-Beispielfolge nachgebaut (Kohl, Zwiebel, Wurzelgemüse, Hülsenfrucht, Gründüngung) | 291,3 bei 4 Beeten: −28,3 % (Gründüngung bringt keinen Ertrag; Salat und Spinat des Merkblatts sind durch Wurzelgemüse und Hülsenfrucht ersetzt) |
| Handbeispiel (drei Familien, Pause 2, drei Jahre, Überangebot 1/2, Brüche) | ein Beet: Wurzelgemüse, Hülsenfrucht, Nachtschatten 132/5 = 26,4 ist die beste der sechs Folgen; zwei Beete: diese Folge und Hülsenfrucht, Nachtschatten, Wurzelgemüse (um ein Jahr verschoben) 1049/20 = 52,45; beide Beete mit derselben Folge nur 204/5 = 40,8 |

## Ehrliche Grenzen

- **Erträge, Vorfrucht-Faktoren und Überangebot sind Annahmen:** Basiserträge 10 / 12 / 8 / 7 / 6 / 5 / 0 (Kohl, Nachtschatten, Kürbis, Wurzelgemüse, Zwiebel, Hülsenfrucht, Gründüngung) in erfundenen Einheiten; Starkzehrer nach Starkzehrer 0,8, nach Mittelzehrer 0,95, nach Hülsenfrucht 1,2, nach Gründüngung 1,3; Mittelzehrer nach Starkzehrer 0,95, nach Mittelzehrer 1,0, nach Hülsenfrucht 1,1, nach Gründüngung 1,15; alle übrigen Faktoren sind 1,0 (Hülsenfrucht und Gründüngung hängen nicht von der Vorfrucht ab). Die Stärke der Vorfrucht-Wirkung skaliert den Abstand zu 1: Faktor = 1 + Stärke · (Grundfaktor − 1). Zuordnung: Kohl, Nachtschatten und Kürbis sind Starkzehrer, Wurzelgemüse und Zwiebel Mittelzehrer, Hülsenfrucht und Gründüngung Nährstoffgeber. Jedes weitere Beet derselben Familie im selben Jahr kostet den halben Basisertrag. Vor dem ersten Jahr stand nichts (keine Vorfrucht, keine Anbaupause aus früheren Jahren). Das Merkblatt nennt dazu keine Zahlen.
- **Anbaupausen nach einem Merkblatt, nicht nach eigener Messung:** „Fruchtfolgen im Gemüsebau“ (Südtiroler Bauernbund, Wissensstand Oktober 2022): Kreuzblütler 4 bis 5 Jahre, Nachtschatten 4, Kürbisgewächse 4 bis 5, Doldenblütler (Möhre) 4 bis 5, Lauchgewächse 4, Busch- und Stangenbohne 3 bis 4, Erbse 5 bis 6. Eine Anbaupause von 4 Jahren heißt hier: mindestens vier Jahre ohne dieselbe Familie auf dem Beet, sie darf frühestens im fünften Jahr danach zurückkehren. Die Demo nimmt als Voreinstellung das untere Ende der Spannen (Kohl 4, Nachtschatten 4, Kürbis 4, Wurzelgemüse 4, Zwiebel 4, Hülsenfrucht 3, also wie die Bohne; die längere Erbsenpause rechnet sie nicht) und bietet das obere Ende zur Wahl; die Kohl-Pause ist ein eigener Regler, weil das Merkblatt auf gefährdeten Flächen (Kohlhernie) längere Pausen als vier Jahre nennt; der Regler reicht bis sieben Jahre, um eine sehr lange Pause zu zeigen. Die Einteilung in Stark- und Mittelzehrer folgt demselben Merkblatt, für ganze Familien vereinfacht (dort z. B. Kopfkohl, Blumenkohl, Tomate und Kürbis als Starkzehrer, Möhre und Zwiebel als Mittelzehrer, Bohne und Erbse als Schwachzehrer; dass die Demo Hülsenfrucht und Gründüngung als Nährstoffgeber rechnet, ist eine Annahme). Doldenblütler (Möhre) sind mit Wurzelgemüse, Lauchgewächse mit Zwiebel gleichgesetzt, eine Vereinfachung. Die Pausen sind im Modell hart; sie ersetzen ein Krankheitsmodell.
- **Die gängige Fünfjahresfolge ist eine Annahme:** Nachtschatten, Kohl, Wurzelgemüse, Zwiebel, Hülsenfrucht (zwei Starkzehrer, zwei Mittelzehrer, eine Hülsenfrucht), eine Vierfelder-Folge (Nachtschatten, Kohl, Wurzelgemüse, Hülsenfrucht) um ein Feld verlängert, weil bei Pausen von vier Jahren keine Folge unter fünf Jahren zulässig ist. Das Merkblatt zeigt eine andere Beispielfolge über fünf Jahre (Blumenkohl, Zwiebel, Salat, Spinat, Gründüngung), die sich mit den sieben Optionen nicht abbilden lässt (Salat und Spinat fehlen); mit Wurzelgemüse und Hülsenfrucht an deren Stelle läge sie bei 4 Beeten 28,3 % unter dem Optimum, weil Gründüngung keinen Ertrag bringt.
- **Nicht modelliert:** Boden- und Krankheitsdruck über die Pause hinaus, Ausfälle und Wetter, Beetgrößen, Zwischenfrüchte außer Gründüngung, Mischkultur, Absatzpreise. Jede Familie hat einen Ertragswert.
- **Der Dauerzyklus nach Karp gilt für ein Einzelbeet** (unendlich lange Folge; Karp, Bericht UCB/ERL M77/47, beschreibt die Formel für den kleinsten Mittelwert von einem festen Startzustand in einem stark zusammenhängenden Graphen, hier gespiegelt auf den größten Mittelwert mit Start in jedem erreichbaren Zustand); die Kopplung der Beete über das Überangebot rechnet nur das Programm über die gewählten Jahre. Gezeigt wird der kürzeste Zyklus mit dem größten mittleren Ertrag; seine Länge hängt an den Annahmen (bei den Reglerwerten der App fünf bis 75 Jahre) und ist kein Gartengesetz.
- **Das Programm kann am Zeitlimit enden** (bei vielen Beeten und Jahren, auch am Rand der Regler, etwa sechs Beete und 24 Jahre): dann ist der „Optimum“-Wert die beste gefundene Lösung, die App nennt die Lücke zur Schranke. Das vorgerechnete Raster gilt für zwölf Jahre, die Pausen des unteren Endes und die genannten Überangebote.
- **Keine Anbauempfehlung** für einen bestimmten Garten. Die Regeln sind Rechenverfahren im Modell.

## Befunde und Korrekturen gegenüber dem Plan

- **Anbaupause = Jahre ohne die Familie (Merkblatt), nicht „einmal in k Jahren“.** Die Vormessung und die erste Fassung der Demo erlaubten dieselbe Familie höchstens einmal in k aufeinanderfolgenden Jahren; das ist eine Pause von k − 1 Jahren und ließ die Familie ein Jahr früher zurück, als das Merkblatt es meint. Die unabhängige Aussagenprüfung fand das; jetzt gilt „mindestens k Jahre ohne die Familie“. **Folgen:** der Dauerzyklus ist fünf statt vier Jahre lang (8,39 statt 8,8875), das Optimum des Standardgartens 406,55 statt 426,45, die Gier verliert 9,2 % statt 8,6 %, die frühere gängige Vierjahresfolge ist unzulässig und wird durch die Fünfjahresfolge ersetzt. Die Orakeltests rechnen die Vormessung mit den entsprechend umgerechneten Pausen (3 / 2 / 1 / 2 / 2 / 2) weiter nach.
- **Anbaupausen nach dem Merkblatt statt nach der Vormessung.** Die Vormessung rechnete mit Fenstern von 4 / 3 / 2 / 3 / 3 / 3 Jahren; das Merkblatt nennt für Nachtschatten, Kürbis, Wurzelgemüse und Zwiebel längere Pausen. Die Demo nimmt das untere Ende der Spannen (4 / 4 / 4 / 4 / 4 / 3 Jahre Pause).
- **Zwiebel ist Mittelzehrer** (Merkblatt), in der Vormessung Schwachzehrer. Das ändert die Zahlen dort, wo Zwiebel gewählt wird (die gängige Folge enthält Zwiebel).
- **Beete 2 bis 6** (der Plan nannte 2 bis 8): schon bei sieben Beeten und zwölf Jahren ließ sich das Programm in 30 Sekunden nicht bis zum Optimum lösen (Lücke zur Schranke 3,3 %), bei acht Beeten nicht (Lücke 7,0 %); das hängt vom Rechner ab.
- **Kein Zufall:** die Demo ist deterministisch, deshalb kein Zufalls-Seed-Regler.
- **Neu gegenüber der Vormessung:** die Länge der besten festen Folge hängt jetzt an den Pausen (mindestens fünf Jahre) und an der Beetzahl und bei sechs Beeten auch am Überangebot (untere Pausen: sechs Jahre mit Überangebot 0,5 oder 1, fünf ohne Überangebot; obere Pausen: immer sechs); das Überangebot ändert außerdem den Abstand der besten festen Folge zum Optimum (bei 4 und 5 Beeten ohne Überangebot 2,55 und 3,46 %, bei Überangebot 0,5 dort 0,0 und 0,24 %); ohne Überangebot steht im Optimum bei 4 und bei 5 Beeten in allen zwölf Jahren dieselbe Familie auf mindestens zwei Beeten.

## Verifikation

- **Kern:** je Einheit eine Handrechnung auf der Mini-Instanz (`tests/test_algorithm.py`, `ffg_hand.py` in Brüchen): alle sechs Folgen eines Beetes und alle 36 Paare von zwei Beeten gegen die vektorisierte Fassung; Vorfrucht-Faktoren, Überangebot, Prüfer der Anbaupause (auch an der Grenze des Fensters), Gier, feste Folgen, Karp-Dauerertrag von Hand (6,65 + 9,5 + 5 + 14,4 + 6,4) / 5.
- **Orakel:** `tests/test_oracle_fruchtfolge_garten.py`: (A1) Aufzählung aller zulässigen Pläne (zwei Beete, drei Jahre, alle sieben Optionen) gegen das Programm; (A2) exakte DP für ein Beet gegen das Programm (6 und 12 Jahre) und gegen die Werte der unabhängigen Fassung der Planung (55,55; 110,5; 4 Beete 426,45; Gier 382,8), umgerechnet auf die Pausen 3 / 2 / 1 / 2 / 2 / 2; (B) Karp gegen Aufzählung zyklischer Folgen und gegen die DP über 96 und 480 Jahre, der kürzeste Zyklus mit größtem Mittel gegen die Aufzählung; (C) rollierend mit vollem Horizont gleich Optimum, alle Pläne bestehen den Prüfer, die Anbaupause an der Horizontgrenze der rollierenden Planung (Lehre aus einem Fehler der Vormessung).
- **Behauptungen:** `tests/test_claims.py` rechnet die Zahlen der Tabelle oben nach (die Zykluslängen bei anderen Reglerwerten an den beiden Rändern); zwei Rasterzellen werden live neu gerechnet.
- **Verdikte, Presets, Randfälle:** `tests/test_verdicts.py`, `tests/test_presets.py` (kein Preset gleicht dem anderen), `tests/test_edge_cases.py` (Gärten an den Rändern der Regler, Horizont größer als die Jahre, Stärke 0 und 2 mit Überangebot 0 und 1, lange Kohl-Pause, Zeitlimit).
- **Oberfläche:** AppTest-Rauchtest (jeder Button, jeder Regler am Minimum und Maximum), Inhaltstest (`tests/test_app.py`, `tests/test_app_content.py`), Layout (Schnellstart oben, fester Kopf, aktives Preset hervorgehoben, `tests/test_layout.py`), Footer, Laufzeit-Importe. Für die App-Tests werden die Zeitlimits des Programms verkürzt, damit ein Lauf Sekunden dauert.

## Tests

113 Tests (`pytest --collect-only -q tests`): Handrechnungen je Einheit, Orakel, Behauptungen der README, Verdikte, Presets, Randfälle, AppTest, Layout, Footer. Die Behauptungs- und Orakeltests dauern am längsten (mehrere Minuten, rechnerabhängig); die App-Tests laufen mit verkürzten Zeitlimits des Programms.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: Tabs „Von Hand“, „Garten planen“, „Dauerzyklus“, „Beetzahl und Vorfrucht“, „Grenzen“, Kernfragen, Expander |
| `data/raster.csv` | vorgerechnetes Raster Beetzahl × Stärke (29 Zellen), erzeugt von `ffg_grid.py` |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `ffg_constants.py` | Familien, Erträge, Anbaupausen (Merkblatt), Regler-Grenzen, Presets |
| `ffg_cycle.py` | Karp-Dauerzyklus, Aufzählung zyklischer Folgen, exakte DP für ein Beet |
| `ffg_evaluation.py` | Kennzahlen und Verdikte |
| `ffg_grid.py` | Referenzraster erzeugen und lesen |
| `ffg_hand.py` | Handbeispiel in exakten Brüchen |
| `ffg_layout.py` | Fester Kopf (Stylesheet) |
| `ffg_model.py` | Garten, Vorfrucht-Faktoren, Ertrag eines Plans, unabhängiger Prüfer der Anbaupause |
| `ffg_opt.py` | gemischt-ganzzahliges Programm (HiGHS) und rollierende Strategie |
| `ffg_pdf_export.py` | PDF-Export (fpdf2) |
| `ffg_presets.py` | Permalink, Presets (Schnellstart in der Seitenleiste, aktives Preset hervorgehoben) |
| `ffg_strategies.py` | Gier, feste Folgen |
| `ffg_texts.py` | Texte, die App und README gemeinsam führen |
| `ffg_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tests/` | Kern, Orakel, Behauptungen, Verdikte, Presets, Randfälle, Oberfläche, Layout, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

- **Eigene Erträge und Vorfrucht-Faktoren eintragen:** nur die Gesamtstärke ist ein Regler.
- **Boden- und Krankheitsmodell, Ausfälle, Wetter, Beetgrößen, Zwischenfrüchte, Mischkultur:** nicht modelliert.
- **Mehr als sechs Beete:** schon bei sieben Beeten und zwölf Jahren erreichte das exakte Programm in 30 Sekunden das Zeitlimit (rechnerabhängig).
- **Die Beispielfolge des Merkblatts** (Blumenkohl, Zwiebel, Salat, Spinat, Gründüngung): Salat und Spinat sind keine Optionen.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Das Raster neu erzeugen (einige Minuten): `python ffg_grid.py`.

Gebaut mit Streamlit, Plotly, NumPy, SciPy (HiGHS) und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
