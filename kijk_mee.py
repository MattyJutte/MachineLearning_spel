from pathlib import Path

from ml_algoritme import (
    MODEL_PAD,
    QLearningAlgoritme,
    laat_algoritme_spelen,
)



AANTAL_SPELLEN = 5

WACHTTIJD_PER_KEUZE = 3.0

TOON_ML_WAARDEN = True
TOON_WISKUNDIGE_CONTROLE = True
TOON_TEKST_ALGORITME_DENKT_NA = False

LOG_OPSLAAN = True
NAAM_LOG_BESTAND = "demonstratie_log.csv"



def main() -> None:
    if not MODEL_PAD.exists():
        print("Er is nog geen getraind model gevonden.")
        print("Start eerst ml_algoritme.py om het algoritme te trainen.")
        return

    algoritme = QLearningAlgoritme.laden(MODEL_PAD)
    laat_algoritme_spelen(
        algoritme=algoritme,
        aantal_spellen=AANTAL_SPELLEN,
        wachttijd=WACHTTIJD_PER_KEUZE,
        log_pad=Path(NAAM_LOG_BESTAND),
        toon_ml_waarden=TOON_ML_WAARDEN,
        toon_wiskundige_controle=TOON_WISKUNDIGE_CONTROLE,
        toon_denkt_na=TOON_TEKST_ALGORITME_DENKT_NA,
        log_opslaan=LOG_OPSLAAN,
    )


if __name__ == "__main__":
    main()
