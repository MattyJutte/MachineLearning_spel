import random
from dataclasses import dataclass
from typing import Optional


HOGER = 1
LAGER = 2


@dataclass
class StapResultaat:
    huidig_getal: int
    nieuw_getal: int
    keuze: int
    goed: bool
    score: int
    afgelopen: bool


class HogerLagerSpel:
    """Herbruikbare spelomgeving voor een mens en een ML-algoritme."""

    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()
        self.huidig_getal = 0
        self.score = 0
        self.afgelopen = True
        self.reset()

    def reset(self) -> int:
        self.huidig_getal = self.rng.randint(1, 20)
        self.score = 0
        self.afgelopen = False
        return self.huidig_getal

    def stap(self, keuze: int) -> StapResultaat:
        if self.afgelopen:
            raise RuntimeError("Het spel is afgelopen. Roep eerst reset() aan.")
        if keuze not in (HOGER, LAGER):
            raise ValueError("Keuze moet 1 (hoger) of 2 (lager) zijn.")

        vorig_getal = self.huidig_getal
        nieuw_getal = self.rng.randint(1, 20)
        goed = (
            keuze == HOGER
            and nieuw_getal >= vorig_getal
            or keuze == LAGER
            and nieuw_getal <= vorig_getal
        )

        if goed:
            self.score += 1
            self.huidig_getal = nieuw_getal
        else:
            self.afgelopen = True

        return StapResultaat(
            huidig_getal=vorig_getal,
            nieuw_getal=nieuw_getal,
            keuze=keuze,
            goed=goed,
            score=self.score,
            afgelopen=self.afgelopen,
        )


def vraag_keuze(huidig_getal: int) -> int:
    while True:
        try:
            keuze = int(
                input(
                    f"Is het volgende getal groter of kleiner dan "
                    f"{huidig_getal}? (1 = groter, 2 = kleiner) "
                )
            )
            if keuze in (HOGER, LAGER):
                return keuze
        except ValueError:
            pass
        print("Voer 1 voor groter of 2 voor kleiner in.")


def speel_zelf() -> None:
    spel = HogerLagerSpel()

    while not spel.afgelopen:
        resultaat = spel.stap(vraag_keuze(spel.huidig_getal))
        if resultaat.goed:
            print(
                f"Goed zo! Je hebt nu {resultaat.score} "
                "goede antwoorden op rij."
            )
        else:
            print(
                f"Helaas, het getal was {resultaat.nieuw_getal}. "
                f"Je score is {resultaat.score}."
            )


if __name__ == "__main__":
    speel_zelf()
