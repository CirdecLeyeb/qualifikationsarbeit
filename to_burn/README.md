# Das hier ist das README

### Hier sind einige Informationen, die sonst in Jupyter Notebooks versteckt

## Inhalt:
- Aufbau der Ordner
- die wichtigsten Funktionen
- Einführung in `result_generation.ipynb`

## Aufbau der Ordner

Es wurde mit python gearbeitet, Interaktion und Auswertung findet ausschließlich über die Jupyter Notebooks (https://docs.jupyter.org/en/latest/start/index.html) statt, also den Dateien mit .ipynb-Endung.
Daten und Messungen wurden hauptsächlich als .csv-Dateien gespeichert um den Zugriff möglichst simpel zu gestalten.

	- data:
			- air_object_img
				- DATASET: 
						alle Bilder für GraphCut, inkl. der Objektrahmen und Farbspektren
				- size_overview.txt: 
						Verzeichnis aller Bilder mit zugehöriger Pixelzahl
			
			- circuits:
						alle Schaltkreisspezifikationen für Flow-Balanced-Bipartition, 
						sowie ein Verzeichnis mit zugehöriger Knotenzahlen
			- all_VOs.csv:
						Tabelle mit Modulen mit SWS und Teilnehmerzahl
			- hoersaele.csv:
						Tabelle mit Hörsälen mit Kapazität und "'Sonderwunsch"'-Marker
		
	- plots:
				Ort zum Ablegen von Graphen, enthält auch die plots, die in BA auftauchen
	- results:
				Rohdaten aller Messungen
		
			- fbb
			- fbb_stepwise
			- graphcut
			- scheduling_network
			- worst_case
		
	- README.md:
		Erklärdatei mit einer Zusammenfassung der wichtigsten Punkte aus presentation_notebook.ipynb}
	- checking_and_calculating.py:
		Selbst geschriebenes Modul mit Prüf- und Vergleichsfunktionen
	- counting_implementation.py:
		Modul mit Flussalgorithmen, wo bei Anwendung Kontrolldaten gesammelt werden
	- fbb_operations.py:
		Modul mit allen Funktionen, die zur Anwendung der FBB-Heuristik benötigt werden
	- graph_generation.py:
		Modul mit allen Funktionen, die Graphen erstellen
	- sensible_implementation.py:
		Modul mit Flussalgorithmen, vom Aufbau identisch zur counting_implementation}, außer, dass keine Kontrolldaten gesammelt werden
	- extensive_documentation.ipynb:
		Jupyter Notebook zum ausführlicher Dokumentation und Erklärungen zu den einzelnen Graphkategorien
	- presentation_notebook.ipynb:
		Jupyter Notebook zum Hereinschnuppern und Ausprobieren
	- result_generation.ipynb:
		Jupyter Notebook zum Generieren von Messungen und plots

## die wichtigsten Funktionen

### Max-Flow-Algorithmen:

 - `very_slow_ford_fulkerson`

Es wird auf sehr ineffektive Weise entlang von Pfaden augmentiert, die per Tiefensuche gefunden werden. Ist **sehr, sehr langsam** und sollte nicht auf Graphen angewendet werden mit mehr als 100 relevanten Knoten.
 - `edmonds_karp`
 
Pfade werden per Breitensuche gefunden und es wird entsprechend augmentiert.
 - `dinic_nach_cherkassky_no_backtrack`
 
Implementierung des Dinic-Algorithmus mit dist-Markierungen im Graphen (entspricht der Erstellung eines Levelgraphen), aber augmentierende Pfade werden immer von neuem von `s`aus gesucht, also ohne "Backtracking".
 - `dinic_nach_cherkassky_old`
 
Implementierung des Dinic-Algorithmus mit "Backtracking", aber das Markieren der "dist" ist nicht ideal.
 - `dinic`
 
Implementierung des Dinic-Algorithmus in der Version, die verglichen werden soll.
 - `karzanov`
 
Implementierung des Preflow-Push-Algorithmus, wahrscheinlich nicht ideal umgesetzt, aber funktional.

### Aufruf mit impl.alg(G, s,t)   =>  Ausgabe ist der Wert des max. Fluss
### Aufruf mit count.alg(G, s,t)   =>  Ausgabe: (Wert des max. Fluss, Anzahl Operationen)

### Die wichtigsten Test-Funktionen

**`check.time_spent`**

**`check.compare_runtimes`**

**`check.compare_ops`**

**`check.plot_compare_ops`** 

**`impl.reset_Graph(G)`**

### Generierungsmethoden
**graph_generation.py** aka create

Im gesamten Projekt wird mit networkx gearbeitet, ein Python-Modul, das für Arbeit mit Graphen geschrieben wurde. Die Dokumentation ist [hier](https://networkx.org/documentation/stable/reference/introduction.html) zu finden. Alle behandelten Graphen sind Instanzen von `nx.DiGraph`. Das bedeutet, es handelt sich um gerichtete Graphen ohne Doppelkanten (wobei gegensätzliche Kanten natürlich möglich sind). Knoten können mit allen möglichen "hashable objects" benannt werden, jedoch nicht mit `None`. Die Kanten sind in Adjazenzlisten gespeichert, die als HashSets umgesetzt sind. Man nutzt `G[v]` um alle ausgehenden Kanten eines Knoten aufzurufen, diese werden als dict zurückgegeben, mit den Zielknoten als keys und den Kanteneigenschaften als value. Daher erhält man durch `G[u][v]`, sofern die Kante (u,v) im Graphen existiert, alle Kanteneigenschaften als dict, zum Beispiel `{f : 0, weight : 3}`.

Einige Generierungsmethoden erstellen Graphen, die vor allem am Anfang zum Testen der anderen Algorithmen gemacht sind, aber auch die drei Kategorien, über die am Ende verglichen werden soll, sind vertreten.

Quasi alle Eigenschaften, wie Kapazität, Fluss, Residualkapzität, etc, werden in den Kanteneigenschaften, wie oben beschrieben gespeichert. Mit `G[u][v]["f"]` (o.ä.) können diese abgerufen werden. Die Kantenkapazität wird unter dem Stichwort `"weight"` gespeichert, Residualkapazität unter `"res"`. Die Graphen besitzen teilweise festgelegte Quellen und Senken, diese sind im Attribut `G.graph["fixed_start"]` abrufbar, falls vorhanden. Teilweise ist es ganz sinnvoll die Graphen in Level zu unterteilen, das Abrufen der Level (sofern bereits berechnet) funktioniert über `G.nodes[n]["subset"]` oder `G.nodes[n]["dist"]`, außerdem ist unter `G.graph["bipartite_layout"]` gespeichert, ob die Knoten im Graphen für die Darstellung als bipartiten Graphen unterteilt sind (dazu mehr bei den Visualisierungsmethoden).

### `worst_case_graph(num_nodes)`

Es wird ein worst-case-Graph entsprechend dem Worst-Case-Szenario erstellt, wie in der BA ausführlich beschrieben. Dabei wird zu Beginn |E| = |V|^(1.5) gesetzt (abgerundet).

### `scheduling_network (n = None, num_module = 30, week_time_slots = [5, 3], num_locations = 4)`
Es wird ein kompliziertes Scheduling Netzwerk erstellt. Die Knoten fallen in drei Kategorien: Die Menge A entspricht allen Modulen, die durch das System "verteilt" werden sollen. Die Menge B besteht aus Knoten der Form `(Modul, Wochentag)` (soll später dafür sorgen, dass Module mit mehreren Terminen in der Woche auf verschiedene Wochentage verteilt werden). Die Menge C besteht aus Tupeln der Form `(Raum, Zeitslot)`. Der Knoten `s` ist mit allen Modulen in A verbunden. Ein Modul ist jeweils für jeden Wochentag mit dem entsprechenden Knoten `(Modul, Wochentag)` verbunden. Ein Knoten aus B ist jedoch nicht notwendigerweise mit allen Raum-Zeitslot-Kombinationen in C verbunden. Dafür führt von jedem Knoten in C eine Kante zu `t`. Ein zulässiger Fluss entspricht damit einer möglichen Raumbelegung durch die Module.

Die Module werden aus der Datei `data/all_VOs.csv` ausgelesen (eine Liste aller Vorlesungen der RWTH im WS22/23), dabei werden auch Werte für die SWS und Teilnehmerzahlen gespeichert. Obendrauf wird zufällig eine Variable `sonderwunsch` auf 0 oder 1 gesetzt. Abhängig von der SWS-Anzahl, wird entschieden, wie viele wöchentliche Termine für ein Modul vergeben werden sollen. Diese Anzahl ist die Kapazität der Kante zwischen `s` und dem jeweiligen Modul. Die Kanten von Menge A nach Menge B haben immer die Kapzität 1.
Die Räumlichkeiten werden aus der Datei `data/hoersaele.csv` ausgelesen (eine Liste aller Hörsäle der RWTH), wobei in dieser Liste für Hörsäle die jeweilige Personenkapazität und entweder den Wert 1 oder 0 für "Sonderwünsche" vorgegeben sind.
Es wird nur genau dann eine Kante mit Kantenkapazität 1 von `(Modul, Wochentag)` (B) nach `(Raum, Zeitslot)` (C), wenn der entsprechende Raum über ausreichend Personenkapazität verfügt und, falls vom Modul erfordert, den Sonderwunsch erfüllt.

Falls `n` gegeben ist, dann wird der Graph mit dieser Anzahl Module und Hörsälen erzeugt:
- `num_module = int(n/6.5)`
- `week_time_slots = [5, int(np.emath.log2(num_module/4))]`
- `num_locations = int(3*num_module/(5*np.emath.log2(num_module/4)))`
Diese Verteilung soll in etwa sicherstellen, dass es immer eine mögliche Verteilung gibt. Ansonsten wird ein Graph erstellt mit `num_module` Modulen, der erste Eintrag von `week_time_slots` gibt die Anzahl Wochentage an, der zweite Eintrag die Anzahl an Zeitslots pro Tag. Der zweite Eintrag kann jedoch auch ein dict sein, mit verschiedenen Listen von Zeitslots, die für die einzelnen Wochentage festgelegt sind.

Für eine Vorlesung werden abhängig von der SWS-Anzahl zwischen 1 und 4 Termine pro Woche vergeben.
Unabhängig davon existiert zusätzlich mit einer 70\%-igen Wahrscheinlichkeit eine Globalübung zur Vorlesung mit der gleichen Teilnehmerzahl und Sonderwunsch-Bedingung. Diese wird unabhängig von der Vorlesung als eigenes Modul betrachtet
Sollte für ein Modul keine Teilnehmerzahl gegeben, was etwa auf etwa 10\% der Daten zutrifft, wird diese zufällig zwischen 0 und 1045 gewählt, wobei die Zufallsverteilung etwa der Verteilung der Teilnehmerzahlen unter den anderen Vorlesungen entspricht.
Die Wahrscheinlichkeit für einen Sonderwunsch bei einer Vorlesung liegt bei 20\%.
Dagegen kann etwa die Hälfte der Hörsäle einen Sonderwunsch erfüllen.

Darüberhinaus gibt es einige Ansätze, wie scheduling network realistischer gemacht werden können:
 - In einem ersten Schritt müssten die Sonderwünsche genauer spezifiert werden, mehrere Kategorien sind denkbar, wie z.B. Barrierefreiheit und Ausstattung.
 - Es lassen sich hier ohne große Aufwand Einschränkungen bei der Verfügbarkeit von einzelnen Räumen umsetzen, wenn bspw. ein Hörsaal zu einem bestimmten Zeitslot für externe Veranstaltungen geblockt werden soll. Dazu müssen nur die zugehörigen Zeitslot/Hörsaal-Knoten `(w_j | z_k | h_\l)` Knoten aus dem Graphen entfernt werden.
 - Wichtig ist auch, dass Überschneidungen vermieden werden von Module, die oft parallel belegt werden. Dazu könnte man den Graphen um eine weitere Ebene ergänzen.
 - Es ist sogar denkbar für Veranstaltungen spezifische Präferenzlisten bezüglich Zeitpunkte und Räume einzuarbeiten. Wenn der Graph über Adjazenzlisten organisiert ist, werden bei üblichen Implementierungen der Breiten- und Tiefensuche die erstgenannten Kanten eines Graphens zuerst geprüft. Auch wenn es schwer ist genau nachzuprüfen, wie gut die Präferenzen im Allgemeinen erfüllt werden, gibt das immerhin schon einen Ansatz.


### `graphcut(n = None, file_name = None, image = None, marking = "full_autmatic")`

Es wird ein Graph erstellt, mit fester Quelle `FGD` und Senke `BKD`, mit dessen Hilfe im GraphCut-Verfahren ein Objekt aus einem "Hintergrund" ausgeschnitten wird. Jeder Knoten außerhalb der Quelle und Senke entspricht einem Pixel im Bild. Für einen maximalen Fluss f entspricht dabei die Menge der im Residualgraphen von `FGD` (foreground) erreichbaren Knoten dem Objekt bzw. Vordergrund. Ein minimaler Cut im Graphen entspricht somit einer Segmentierung des Bildes in Vorder- und Hintergrund. Jeder Knoten ist mit einer Kante von der Quelle und einer Kante zur Senke, sowie einer Menge an Nachbarpixel (mit Doppelkanten) im Bild verbunden.

Unter `data\air_object_img` ist eine große Sammlung von Aufnahmen von Drohnen (Landschaftsaufnahmen auf denen eine fliegende Drohne zu sehen ist, nicht Bilder, die von einer Drohne aufgenommen wurden) gespeichert, jeweils mit einem Rechteck, welches die Drohne definitiv enthält. Dazu wurden für einige Bilder die Farbverteilungen der Drohnen gespeichert, erzeugt durch händisches Auswählen von Objektpixeln in einer relevanten Anzahl Bilder.

Zur Erstellung des Graphen wird folgendermaßen vorgegangen: In einem Bild wird das Rechteck extrahiert, dass die Drohne enthält. Alle Pixel, die außerhalb des Rechtecks liegen bilden die Grundlage für die Farbverteilung des Hintergrunds. Anschließend wird die am nächsten liegende, gespeicherte Farbverteilung des Objekts geladen.

Die Kantenkapazitäten werden so gewählt, dass sie zwischen zwei benachbarten Pixeln besonders niedrig sind, wenn sich die Farben stark unterscheiden und umgekehrt besitzen ähnlich gefärbte benachbarte Pixel eine Kante mit besonders hoher Kapazität. Das hat zur Folge, dass der Cut am Ende eher zwischen Pixeln liegt, die sich farblich stärker unterscheiden.
Die Kapazität einer Kante von der Quelle zu einem Pixel wird so gewählt, dass sie besonders hoch ist, wenn die Farbe des Pixels im Hintergrund kaum vorkommt. Anders herum erhalten Kanten von Pixeln zur Senke hohe Kapazitäten, wenn das Pixel nach der Farbverteilung des Objekts, wahrscheinlich nicht Teil des Objekts ist, siehe BA.
Die genauen Formeln sind in \[BJ01\] aufgeführt, nach einigen Versuchen wurden dabei $\beta = 20$ und $\gamma = 15$ festgelegt.

Wenn `n` gegeben ist, wird automatisch ein Drohnenbild gesucht, sodass die Anzahl Pixel und damit die Anzahl Knoten möglichst nahe bei `n` liegen. Falls `file_name` gegeben ist, wird entsprechend das Bild ausgewählt. Der Parameter `marking` bestimmt wie das Rechteck und die Farbverteilungen berechnet werden. Im Fall von `"full_automatic"` wird automatisch das gespeicherte Rechteck abgerufen und die nächstgelegene gespeicherte Farbverteilung. Bei `"half_autmatic"` wird das Rechteck automatisch aufgerufen, aber der Nutzer wird dazu aufgefordert einige Pixel zu markieren, die definitiv Teil des Objekts sind (Pixel einzeln markieren und zum Bestätigen außerhalb des Bildes tippen). Bei `"manual"` wird der Nutzer erst noch dazu aufgefordert mit zwei Klicks ein Rechteck um das Objekt zu ziehen, bevor die Pixel ausgewählt werden sollen.

### `fbb(n = None, specific = None)`

Es wird aus den gespeicherten Schaltkreisspezifikationen ein Graph für Flow-Balanced-Bipartition erstellt, entsprechend der Beschreibung in der Arbeit. Wenn `n` gegeben ist, wird so eine Spezifikation gesucht, sodass die resultierende Anzahl Knoten möglichst nahe bei `n` liegt. Es wird dabei nicht unbedingt direkt die nächstliegende Spezifikationn gewählt, da zufällig unter den naheliegenden Spezifikationen gewählt wird, mit einer höheren Wahrscheinlichkeit je näher die resultierende Knotenanzahl ist. 

Falls `specific` gegeben ist, wird de entsprechende Datei aus dem Ordner `data\circuits` ausgewählt. 

## Einführung in `result_generation.ipynb`

In diesem Notebook gibt es vier Abschnitte:

 1. Messungen durchführen: Dabei wird neben den Namen der Algorithmen als str (bspw. `["edmonds_karp", "dinic", "karzanov"]`), eine Liste von Knotenanzahlen, über die die Tests durchgeführt werden sollen, übergeben. Außerdem kann eingestellt werden, wie viele Graphen jeweils pro Größe geprüft werden oder ob Tests 	auf speziellen Graph-instanzen durchgeführt werden sollen 	(dabei wird bei fbb der Name statt einer Graphinstanz übergeben)
	- processing_comparison(
               alg_names, 
               node_count = [100, 125, 150], 
               graph_type = "scheduling_network",
               num_of_tries = 10,
               specific_graphs = None )
	- processing_fbb_comparison(
               alg_names, 
               node_count = [100, 125, 150], 
               num_of_tries = 10,
               specifics = None)
 2. Daten einlesen

	- get_data_smart für die üblichen Daten
	- get_data_fbb_stepwise für fbb_stepwise (dort sind die Daten pro Heuristikschritt aufgenommen)

 3. Prüfen der Kontrolldaten

Die untenstehende Funktion sucht eine lineare Funktion, welche die Zeit als Linearkombination der verschiedenen Operationen darstellen soll. Ziel war es festzustellen ob oder noch besser, welche Messungen durch andere Aufgaben des Computers beeinträchtigt wurden.

Die Ergebnisse sind ernüchternd. Es sind zwar bei einigen Versuchsreihen vor allem Ausschläge am Anfang oder bei möglichen Unterbrechungen zu sehen (zu den erwarteten Zeitpunkten an denen der Computer wahrscheinlich weniger Arbeitsspeicher den Messungen zuwenden konnte), aber die Koeffizienten sind teilweise negativ was keinen Sinn ergibt.

Es ist möglich, dass das durch lineare Abhängigkeiten zwischen den Anzahlen erzeugt wird, aber das erklärt nicht, wieso sich über alle Versuchsreihen kein Trend abzeichnet, dass eine Operation mehr Gewicht hätte als eine andere.

Da die gefundenen Ausreißer beim worst-case und graph cut (insbesondere bei Dinic) scheinbar kaum Auswirkungen auf die Abweichungen der Regression haben, wird damit dieser Teil als nicht erfolgreich abgeschlossen.

 4.  Daten plotten: sehr viele Funktionen, die meisten sind darauf ausgelegt die Daten auf loglog aufzutragen und eine regressierende Gerade darüberzulegen
 
 
 
 