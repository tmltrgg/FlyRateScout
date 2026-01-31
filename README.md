# FlyRateScout

Ein intelligenter Flug-Scraper für Ryanair, geschrieben in Python.  
Das Tool sucht automatisch nach den günstigsten Hin- und Rückflug-Kombinationen basierend auf flexiblen Reisedaten und einer gewünschten Reisedauer.

##Features

* Flexible Suche:Unterstützung für Datumsbereiche (z.B. "Irgendwann zwischen 1. und 10. August").
* Smart Matching: Findet IATA-Flughafencodes automatisch anhand von Städtenamen (inkl. Fuzzy Search bei Tippfehlern).
* Preis-Optimierung: Berechnet die günstigste Kombination für verschiedene Aufenthaltsdauern.

## Technologien

* Python 3
* Ryanair API (unofficial usage)
* Levenshtein Distance (für Textähnlichkeit)

##Installation & Start

1.  Repository klonen:
    ```bash
    git clone [https://github.com/DEIN_USER/FlyRateScout.git](https://github.com/DEIN_USER/FlyRateScout.git)
    cd FlyRateScout
    ```

2.  Abhängigkeiten installieren:
    ```bash
    pip install -r requirements.txt
    ```

3.  Datenbanken sicherstellen:
    Stelle sicher, dass `airports.csv` und `countries.csv` im Hauptverzeichnis liegen.

4.  Starten:
    ```bash
    python main.py
    ```