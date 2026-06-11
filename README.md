# Hoger/Lager met Q-learning

Dit project bevat:

- `hetSpel.py`: zelf het Hoger/Lager-spel spelen.
- `ml_algoritme.py`: het Q-learning-algoritme trainen en testen.
- `kijk_mee.py`: rustig meekijken terwijl het getrainde algoritme speelt.
- `q_table.json`: het getrainde model.
- `training_log.csv`: alle keuzes tijdens de training.
- `evaluatie_log.csv`: de automatische controle na de training.
- `demonstratie_log.csv`: de keuzes uit de kijkmodus.

## Zelf spelen

```powershell
.\venv\Scripts\python.exe .\hetSpel.py
```

## Algoritme trainen en testen

```powershell
.\venv\Scripts\python.exe .\ml_algoritme.py
```

## Makkelijk meekijken

Open `kijk_mee.py`. Bovenaan staan de instellingen die je zelf mag aanpassen:

- `AANTAL_SPELLEN`: hoeveel spellen het algoritme speelt.
- `WACHTTIJD_PER_KEUZE`: hoeveel seconden hij voor een keuze wacht.
- `TOON_ML_WAARDEN`: toon of verberg de Q-waarden.
- `TOON_WISKUNDIGE_CONTROLE`: toon of de keuze optimaal is.
- `TOON_TEKST_ALGORITME_DENKT_NA`: toon of verberg de denk-tekst.
- `LOG_OPSLAAN`: sla de demonstratie wel of niet op als CSV.
- `NAAM_LOG_BESTAND`: bepaal de naam van het CSV-bestand.

Start daarna alleen dit bestand:

```powershell
.\venv\Scripts\python.exe .\kijk_mee.py
```

## Wat leert het algoritme?

De toestand is het huidige getal van 1 tot en met 20. De mogelijke acties zijn
`hoger` en `lager`. Een goede voorspelling geeft beloning `+1`; een verkeerde
voorspelling geeft `-1`.

Als het volgende getal gelijk is aan het huidige getal, zijn zowel `hoger` als
`lager` goed. Bij bijvoorbeeld 5 gevolgd door 5 krijgt het algoritme dus bij
beide keuzes een punt.

Na de training hoort het algoritme dit beleid te hebben geleerd:

- bij 1 tot en met 10: kies hoger;
- bij 11 tot en met 20: kies lager.

De evaluatie slaagt wanneer het algoritme minimaal vijf keer achter elkaar de
wiskundig beste keuze maakt.
