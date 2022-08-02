# Der Dinic-Algorithmus -- von Cedric Beyel

# Zeitplan für die Bachelor-Arbeit

16.07.2022

Grobe Gliederung:

1.  Einführung

    a.  Thematische Einleitung

    b.  Problemdefinition

    c.  Historie des Problems/frühere Ansätze

2.  Hauptteil (Theorie-Teil)

    a.  Entstehungsgeschichte

    b.  Konzept

    c.  Umsetzung inkl. Pseudo-Code

    d.  Korrektheit

    e.  Laufzeit

    f.  Spätere Anpassungen

    g.  Schwachstellen des DA

3.  Rechenstudie

    a.  Vorhaben

    b.  Beschreibung des Vorgehens

    c.  Erklärung der Implementierungen

    d.  Hypothese

    e.  Zusammenfassung der Ergebnisse

4.  Auswertung

    a.  Vergleich der Ergebnisse mit der Hypothese

    b.  Einordnen der Ergebnisse

    c.  Interpretation

    d.  Ausblick

Schritte in meiner Schreibarbeit:

1.  Erste Formulierung -- Festhalten des Schreibplans mit etwa einem
    Stichpunkt pro Satz

2.  Ausformulieren -- Bilden vollständiger Sätze

3.  Überarbeiten -- Formulierungen und Formatierung anpassen,
    Dokumentstruktur „zurechtrücken"

+-------------------+-------------------------------------------------+
| 18.07. -- 31.07.: | -   Finden und Ordnen von relevanter Literatur  |
|                   |     (Erstellung Lit.-Verzeichnis)               |
|                   |                                                 |
|                   | -   Erstellen des Dokuments, in dem Textblöcke  |
|                   |     später eingefügt werden                     |
|                   |                                                 |
|                   | -   Festlegen eines roten Fadens für            |
|                   |     Theorie-Teil und Auswertung (deutlich       |
|                   |     konkreter als in der Gliederung)            |
|                   |                                                 |
|                   | > Ausformulieren: Einleitung -                  |
|                   | > „Problemdefinition"                           |
|                   |                                                 |
|                   | -   „Historie des Problems/frühere Ansätze"     |
+===================+=================================================+
| 01.08. -- 07.08.: | -   **Beratungstreffen** zum eingeschlagenen    |
|                   |     Weg beim Theorie-Teil                       |
|                   |                                                 |
|                   | -   Anmeldung der Arbeit                        |
|                   |                                                 |
|                   | -   Implementierung der ausgewählten            |
|                   |     Algorithmen (aktuelle Liste: Edmonds-Karp,  |
|                   |     Dinitz' Algorithmus in der ursprünglichen   |
|                   |     Form, DA von Even und Itai, Implementation  |
|                   |     des DA von Cherkassky)                      |
|                   |                                                 |
|                   | > Erste Formulierungen: Hauptteil -             |
|                   | > „Entstehungsgeschichte"                       |
|                   |                                                 |
|                   | -   „Konzept"                                   |
|                   |                                                 |
|                   | -   „Umsetzung inkl. Pseudo-Code"               |
+-------------------+-------------------------------------------------+
| 08.08. -- 18.08.: | > Erste Formulierungen: Hauptteil -             |
|                   | > „Korrektheit"                                 |
|                   |                                                 |
|                   | -   „Laufzeit"                                  |
|                   |                                                 |
|                   | -   „spätere Anpassungen"                       |
|                   |                                                 |
|                   | -   „Schwachstellen des DA"                     |
+-------------------+-------------------------------------------------+
| 19.08. -- 21.08.: | -   Graphkategorien für Rechenstudie überlegen  |
|                   |                                                 |
|                   | -   gezielte Grapherstellung implementieren     |
|                   |                                                 |
|                   | > Erste Formulierungen: Rechenstudie -          |
|                   | > „Vorhaben"                                    |
|                   |                                                 |
|                   | -   „Beschreibung des Vorgehens"                |
+-------------------+-------------------------------------------------+
| 22.08. -- 31.08.: | -   **Beratungstreffen** zu Formulierung des    |
|                   |     Hauptteils und zur Rechenstudie             |
|                   |                                                 |
|                   | -   Durchführung der Rechenstudie               |
|                   |                                                 |
|                   | > Erste Formulierungen: Rechenstudie -          |
|                   | > „Erklärung der Implementierungen"             |
|                   | >                                               |
|                   | > Ausformulieren: Hauptteil (Teil I)            |
|                   | >                                               |
|                   | > Rechenstudie -- „Hypothese"                   |
+-------------------+-------------------------------------------------+
| 01.09. -- 07.09.: | -   Ordnen der Ergebnisse der Rechenstudie      |
|                   |                                                 |
|                   | > Erste Formulierungen: Rechenstudie -          |
|                   | > „Zusammenfassung der Ergebnisse"              |
|                   | >                                               |
|                   | > Auswertung - „Vergleich mit Hypothese"        |
|                   |                                                 |
|                   | -   „Einordnen der Ergebnisse"                  |
|                   |                                                 |
|                   | > Ausformulieren: Hauptteil (Teil II)           |
|                   | >                                               |
|                   | > Überarbeiten: Einleitung                      |
+-------------------+-------------------------------------------------+
| 08.09. -- 14.09.: | -   **Beratungstreffen** zu Ergebnissen der     |
|                   |     Rechenstudie und Auswertung                 |
|                   |                                                 |
|                   | > Erste Formulierungen: Auswertung - „Erklärung |
|                   | > der Ergebnisse",                              |
|                   |                                                 |
|                   | -   „Interpretation"                            |
|                   |                                                 |
|                   | -   „Ausblick"                                  |
|                   |                                                 |
|                   | > Ausformulieren: Hauptteil (Teil III)          |
|                   | >                                               |
|                   | > Rechenstudie - „Vorhaben",                    |
|                   |                                                 |
|                   | -   „Beschreibung des Vorgehens"                |
|                   |                                                 |
|                   | -   „Erklärung der Implementierungen"           |
+-------------------+-------------------------------------------------+
| 15.09. -- 25.09.  | -   Erstellen der Grafiken mit den Ergebnissen  |
|                   |     der Rechenstudie                            |
|                   |                                                 |
|                   | > Ausformulieren: Rechenstudie -                |
|                   | > „Zusammenfassung der Ergebnisse"              |
|                   | >                                               |
|                   | > Auswertung - „Vergleich mit Hypothese"        |
|                   |                                                 |
|                   | -   „Einordnen der Ergebnisse"                  |
|                   |                                                 |
|                   | -   „Interpretation"                            |
|                   |                                                 |
|                   | -   „Ausblick"                                  |
|                   |                                                 |
|                   | > Überarbeiten: Hauptteil                       |
+-------------------+-------------------------------------------------+
| 26.09. -- 09.10.  | -   Struktur des LaTeX-Dokuments finalisieren   |
|                   |                                                 |
|                   | > Überarbeiten: Hauptteil                       |
|                   | >                                               |
|                   | > Rechenstudie                                  |
+-------------------+-------------------------------------------------+
| 10.10. -- 16.10.  | > Überarbeiten: Rechenstudie                    |
|                   | >                                               |
|                   | > Auswertung                                    |
|                   |                                                 |
|                   | -   Gegenlesen lassen                           |
+-------------------+-------------------------------------------------+
| 17.10. -- 31.10.  | -   Puffer, falls Arbeitsaufwand unterschätzt   |
|                   |     wurde                                       |
|                   |                                                 |
|                   | -   Abgabe                                      |
+-------------------+-------------------------------------------------+
