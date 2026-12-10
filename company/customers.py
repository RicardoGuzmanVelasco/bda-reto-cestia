"""The customers of Cestia (always the same ones)."""
from __future__ import annotations

import random

from shop.store import Customer

_FIRST = ["lucia", "hugo", "martina", "mateo", "sofia", "leo", "julia", "daniel", "paula", "alvaro",
          "carmen", "pablo", "elena", "diego", "irene", "marcos", "noa", "adrian", "vega", "ruben"]
_LAST = ["garcia", "fernandez", "lopez", "martinez", "sanchez", "perez", "gomez", "martin",
         "jimenez", "ruiz", "hernandez", "diaz", "moreno", "alvarez", "romero", "navarro"]

DEVICES = {"ios": "ios-3.1.4", "android": "android-3.2.0", "web": "web-2026.11"}


def customers(n: int, seed: int = 2026) -> list[Customer]:
    rng = random.Random(seed)
    result = []
    for i in range(1, n + 1):
        first, last = rng.choice(_FIRST), rng.choice(_LAST)
        device = rng.choices(list(DEVICES), weights=[35, 40, 25])[0]
        result.append(Customer(
            id=f"u{i:04d}",
            name=f"{first.title()} {last.title()}",
            email=f"{first}.{last}{i}@example.com",
            device=device,
            app_version=DEVICES[device],
            card_number="4" + "".join(str(rng.randint(0, 9)) for _ in range(15)),
        ))
    return result
