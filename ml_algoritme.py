import argparse
import csv
import json
import random
import time
from pathlib import Path
from typing import Dict, Optional

from hetSpel import HOGER, LAGER, HogerLagerSpel


MODEL_PAD = Path("q_table.json")
TRAINING_LOG_PAD = Path("training_log.csv")
EVALUATIE_LOG_PAD = Path("evaluatie_log.csv")
DEMONSTRATIE_LOG_PAD = Path("demonstratie_log.csv")
ACTIES = (HOGER, LAGER)


def actie_naam(actie: int) -> str:
    return "hoger" if actie == HOGER else "lager"


def wiskundig_beste_actie(getal: int) -> int:
    """Kies de actie met de grootste kans op een correct volgend getal."""
    kans_hoger = (21 - getal) / 20
    kans_lager = getal / 20
    return HOGER if kans_hoger >= kans_lager else LAGER


class QLearningAlgoritme:
    def __init__(
        self,
        discount_factor: float = 0.0,
        epsilon: float = 1.0,
        epsilon_min: float = 0.10,
        epsilon_decay: float = 0.9999,
        rng: Optional[random.Random] = None,
    ):
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.rng = rng or random.Random()
        self.q_table: Dict[int, Dict[int, float]] = {
            getal: {HOGER: 0.0, LAGER: 0.0} for getal in range(1, 21)
        }
        self.bezoeken: Dict[int, Dict[int, int]] = {
            getal: {HOGER: 0, LAGER: 0} for getal in range(1, 21)
        }

    def kies_actie(self, toestand: int, trainen: bool = True) -> int:
        if trainen and self.rng.random() < self.epsilon:
            return self.rng.choice(ACTIES)

        waarden = self.q_table[toestand]
        beste_waarde = max(waarden.values())
        beste_acties = [
            actie for actie, waarde in waarden.items() if waarde == beste_waarde
        ]
        return self.rng.choice(beste_acties)

    def leer(
        self,
        toestand: int,
        actie: int,
        beloning: float,
        volgende_toestand: int,
        afgelopen: bool,
    ) -> None:
        huidige_q = self.q_table[toestand][actie]
        self.bezoeken[toestand][actie] += 1
        learning_rate = 1.0 / self.bezoeken[toestand][actie]
        toekomstige_q = (
            0.0
            if afgelopen
            else max(self.q_table[volgende_toestand].values())
        )
        doel = beloning + self.discount_factor * toekomstige_q
        self.q_table[toestand][actie] += learning_rate * (doel - huidige_q)

    def verlaag_epsilon(self) -> None:
        self.epsilon = max(
            self.epsilon_min, self.epsilon * self.epsilon_decay
        )

    def opslaan(self, pad: Path = MODEL_PAD) -> None:
        gegevens = {
            "epsilon": self.epsilon,
            "q_table": {
                str(getal): {
                    str(actie): waarde for actie, waarde in acties.items()
                }
                for getal, acties in self.q_table.items()
            },
            "bezoeken": {
                str(getal): {
                    str(actie): aantal for actie, aantal in acties.items()
                }
                for getal, acties in self.bezoeken.items()
            },
        }
        pad.write_text(json.dumps(gegevens, indent=2), encoding="utf-8")

    @classmethod
    def laden(
        cls, pad: Path = MODEL_PAD, rng: Optional[random.Random] = None
    ) -> "QLearningAlgoritme":
        gegevens = json.loads(pad.read_text(encoding="utf-8"))
        algoritme = cls(epsilon=gegevens.get("epsilon", 0.0), rng=rng)
        algoritme.q_table = {
            int(getal): {
                int(actie): float(waarde)
                for actie, waarde in acties.items()
            }
            for getal, acties in gegevens["q_table"].items()
        }
        algoritme.bezoeken = {
            int(getal): {
                int(actie): int(aantal)
                for actie, aantal in acties.items()
            }
            for getal, acties in gegevens.get("bezoeken", {}).items()
        } or {
            getal: {HOGER: 0, LAGER: 0} for getal in range(1, 21)
        }
        return algoritme


LOG_VELDEN = [
    "episode",
    "stap",
    "score_voor_keuze",
    "huidig_getal",
    "keuze",
    "nieuw_getal",
    "goed",
    "score_na_keuze",
    "beloning",
    "wiskundig_beste_keuze",
    "keuze_was_optimaal",
    "epsilon",
]


def train_algoritme(
    episodes: int = 100000,
    seed: int = 42,
    log_pad: Path = TRAINING_LOG_PAD,
) -> QLearningAlgoritme:
    rng = random.Random(seed)
    algoritme = QLearningAlgoritme(rng=rng)
    spel = HogerLagerSpel(rng=rng)

    with log_pad.open("w", newline="", encoding="utf-8") as log_bestand:
        schrijver = csv.DictWriter(log_bestand, fieldnames=LOG_VELDEN)
        schrijver.writeheader()

        for episode in range(1, episodes + 1):
            toestand = spel.reset()
            stap_nummer = 0

            while not spel.afgelopen:
                stap_nummer += 1
                score_voor = spel.score
                actie = algoritme.kies_actie(toestand, trainen=True)
                optimale_actie = wiskundig_beste_actie(toestand)
                resultaat = spel.stap(actie)
                beloning = 1.0 if resultaat.goed else -1.0
                volgende_toestand = spel.huidig_getal

                algoritme.leer(
                    toestand,
                    actie,
                    beloning,
                    volgende_toestand,
                    resultaat.afgelopen,
                )
                schrijver.writerow(
                    {
                        "episode": episode,
                        "stap": stap_nummer,
                        "score_voor_keuze": score_voor,
                        "huidig_getal": toestand,
                        "keuze": actie_naam(actie),
                        "nieuw_getal": resultaat.nieuw_getal,
                        "goed": resultaat.goed,
                        "score_na_keuze": resultaat.score,
                        "beloning": beloning,
                        "wiskundig_beste_keuze": actie_naam(
                            optimale_actie
                        ),
                        "keuze_was_optimaal": actie == optimale_actie,
                        "epsilon": round(algoritme.epsilon, 6),
                    }
                )
                toestand = volgende_toestand

            algoritme.verlaag_epsilon()

    algoritme.opslaan()
    return algoritme


def evalueer_algoritme(
    algoritme: QLearningAlgoritme,
    doel_streak: int = 5,
    maximaal_aantal_keuzes: int = 1000,
    seed: int = 2026,
    log_pad: Path = EVALUATIE_LOG_PAD,
) -> bool:
    rng = random.Random(seed)
    algoritme.rng = rng
    spel = HogerLagerSpel(rng=rng)
    episode = 1
    stap_nummer = 0
    optimale_streak = 0
    beste_streak = 0

    with log_pad.open("w", newline="", encoding="utf-8") as log_bestand:
        schrijver = csv.DictWriter(log_bestand, fieldnames=LOG_VELDEN)
        schrijver.writeheader()

        for _ in range(maximaal_aantal_keuzes):
            if spel.afgelopen:
                episode += 1
                stap_nummer = 0
                spel.reset()

            stap_nummer += 1
            toestand = spel.huidig_getal
            score_voor = spel.score
            actie = algoritme.kies_actie(toestand, trainen=False)
            optimale_actie = wiskundig_beste_actie(toestand)
            is_optimaal = actie == optimale_actie
            resultaat = spel.stap(actie)

            optimale_streak = optimale_streak + 1 if is_optimaal else 0
            beste_streak = max(beste_streak, optimale_streak)
            schrijver.writerow(
                {
                    "episode": episode,
                    "stap": stap_nummer,
                    "score_voor_keuze": score_voor,
                    "huidig_getal": toestand,
                    "keuze": actie_naam(actie),
                    "nieuw_getal": resultaat.nieuw_getal,
                    "goed": resultaat.goed,
                    "score_na_keuze": resultaat.score,
                    "beloning": 1.0 if resultaat.goed else -1.0,
                    "wiskundig_beste_keuze": actie_naam(
                        optimale_actie
                    ),
                    "keuze_was_optimaal": is_optimaal,
                    "epsilon": 0.0,
                }
            )

            if optimale_streak >= doel_streak:
                
                return True

    print(
        f"NIET GESLAAGD: beste reeks was {beste_streak}; "
        f"het doel was {doel_streak}."
    )
    return False


def toon_geleerd_beleid(algoritme: QLearningAlgoritme) -> None:
    print("\nGeleerd beleid:")
    print("Getal | Keuze  | Optimaal | Q(hoger) | Q(lager)")
    for getal in range(1, 21):
        keuze = algoritme.kies_actie(getal, trainen=False)
        optimaal = wiskundig_beste_actie(getal)
        waarden = algoritme.q_table[getal]
        print(
            f"{getal:>5} | {actie_naam(keuze):<6} | "
            f"{str(keuze == optimaal):<8} | "
            f"{waarden[HOGER]:>8.3f} | {waarden[LAGER]:>8.3f}"
        )


def laat_algoritme_spelen(
    algoritme: QLearningAlgoritme,
    aantal_spellen: int = 5,
    wachttijd: float = 1.0,
    log_pad: Path = DEMONSTRATIE_LOG_PAD,
    toon_ml_waarden: bool = True,
    toon_wiskundige_controle: bool = True,
    toon_denkt_na: bool = True,
    log_opslaan: bool = True,
) -> None:
    spel = HogerLagerSpel()
    optimale_streak = 0
    beste_streak = 0

    velden = [
        "spel",
        "stap",
        "huidig_getal",
        "keuze",
        "q_hoger",
        "q_lager",
        "wiskundig_beste_keuze",
        "keuze_was_optimaal",
        "nieuw_getal",
        "goed",
        "score",
    ]

    print("\n=== KIJK MEE MET HET ML-ALGORITME ===")
    print(f"Het algoritme wacht {wachttijd:g} seconde(n) voor iedere keuze.")

    log_bestand = (
        log_pad.open("w", newline="", encoding="utf-8")
        if log_opslaan
        else None
    )
    schrijver = (
        csv.DictWriter(log_bestand, fieldnames=velden)
        if log_bestand
        else None
    )
    if schrijver:
        schrijver.writeheader()

    try:
        for spel_nummer in range(1, aantal_spellen + 1):
            spel.reset()
            stap_nummer = 0
            print(f"\n--- Spel {spel_nummer} ---")

            while not spel.afgelopen:
                stap_nummer += 1
                getal = spel.huidig_getal
                waarden = algoritme.q_table[getal]

                print(f"\nHet huidige getal is: {getal}")
                if toon_denkt_na:
                    print("Het algoritme denkt na...")
                time.sleep(wachttijd)

                keuze = algoritme.kies_actie(getal, trainen=False)
                optimale_actie = wiskundig_beste_actie(getal)
                is_optimaal = keuze == optimale_actie
                optimale_streak = optimale_streak + 1 if is_optimaal else 0
                beste_streak = max(beste_streak, optimale_streak)

                print(f"Het algoritme kiest: {actie_naam(keuze).upper()}")
                if toon_ml_waarden:
                    print(
                        "ML-waarden: "
                        f"hoger={waarden[HOGER]:.3f}, "
                        f"lager={waarden[LAGER]:.3f}"
                    )
                if toon_wiskundige_controle:
                    print(
                        "Wiskundige controle: "
                        f"{'OPTIMAAL' if is_optimaal else 'NIET OPTIMAAL'}"
                    )

                resultaat = spel.stap(keuze)
                print(f"Het volgende getal is: {resultaat.nieuw_getal}")
                if resultaat.goed:
                    print(f"Goed gekozen! Score: {resultaat.score}")
                else:
                    print(f"Verkeerd gekozen. Eindscore: {resultaat.score}")

                if schrijver:
                    schrijver.writerow(
                        {
                            "spel": spel_nummer,
                            "stap": stap_nummer,
                            "huidig_getal": getal,
                            "keuze": actie_naam(keuze),
                            "q_hoger": round(waarden[HOGER], 6),
                            "q_lager": round(waarden[LAGER], 6),
                            "wiskundig_beste_keuze": actie_naam(
                                optimale_actie
                            ),
                            "keuze_was_optimaal": is_optimaal,
                            "nieuw_getal": resultaat.nieuw_getal,
                            "goed": resultaat.goed,
                            "score": resultaat.score,
                        }
                    )
    finally:
        if log_bestand:
            log_bestand.close()

    print("\n=== DEMONSTRATIE AFGELOPEN ===")
    print(f"Beste reeks optimale keuzes: {beste_streak}")
    if log_opslaan:
        print(f"Logboek opgeslagen in {log_pad}.")


def maak_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Train en test een Q-learning-algoritme voor Hoger/Lager."
    )
    parser.add_argument(
        "--episodes",
        type=int,
        default=100000,
        help="Aantal trainingsspellen (standaard: 100000).",
    )
    parser.add_argument(
        "--alleen-evalueren",
        action="store_true",
        help="Laad q_table.json en voer alleen de evaluatie uit.",
    )
    parser.add_argument(
        "--kijken",
        action="store_true",
        help="Bekijk rustig hoe het opgeslagen model het spel speelt.",
    )
    parser.add_argument(
        "--spellen",
        type=int,
        default=5,
        help="Aantal spellen in de kijkmodus (standaard: 5).",
    )
    parser.add_argument(
        "--wachttijd",
        type=float,
        default=1.0,
        help="Seconden wachten voor een keuze (standaard: 1).",
    )
    return parser


def main() -> None:
    argumenten = maak_parser().parse_args()

    if argumenten.kijken:
        if not MODEL_PAD.exists():
            raise FileNotFoundError(
                "q_table.json bestaat nog niet. Train eerst het algoritme."
            )
        algoritme = QLearningAlgoritme.laden()
        laat_algoritme_spelen(
            algoritme,
            aantal_spellen=argumenten.spellen,
            wachttijd=argumenten.wachttijd,
        )
        return

    if argumenten.alleen_evalueren:
        if not MODEL_PAD.exists():
            raise FileNotFoundError(
                "q_table.json bestaat nog niet. Train eerst het algoritme."
            )
        algoritme = QLearningAlgoritme.laden()
    else:
        print(f"Algoritme trainen met {argumenten.episodes} episodes...")
        algoritme = train_algoritme(episodes=argumenten.episodes)
        print(f"Model opgeslagen in {MODEL_PAD}.")

    toon_geleerd_beleid(algoritme)
    geslaagd = evalueer_algoritme(algoritme)
    print(f"Evaluatielog opgeslagen in {EVALUATIE_LOG_PAD}.")
    raise SystemExit(0 if geslaagd else 1)


if __name__ == "__main__":
    main()
