"""Confirmatory-only domains and truth tables. Never imported by the search."""

from itertools import product
from .worlds import pair

DOMAINS = [
    "depth salinity turbidity oxygen|water depth,salt concentration,cloudiness,dissolved oxygen",
    "grants expenditures donations reserves|awards,disbursements,contributions,retained funds",
    "checkouts renewals returns fines|books borrowed,extensions,books brought back,late charges",
    "vacancy occupancy arrivals departures|empty rooms,filled rooms,check ins,check outs",
    "capacity generation consumption losses|maximum output,energy produced,power used,wasted energy",
    "rain snow sunshine frost|liquid precipitation,snowfall,sun hours,ice days",
]
FAMILIES = {
    "odd": [x for x in product([0, 1], repeat=3) if sum(x) % 2],
    "conditional": [x for x in product([0, 1], repeat=3) if (x[1] if x[0] else x[2])],
}


def reserve(family):
    seed = {"odd": 831000, "conditional": 947000}[family]
    for i in range(72):
        for d, k in pair(
            i,
            DOMAINS[(i // 6) % 6],
            seed,
            FAMILIES[family],
            ["{x} logged under {w}", "{w} | {x}", "Value of {w} — {x}"],
        ):
            yield d, dict(k, family=family)
