"""The products and the coupons of Cestia."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    category: str
    price: Decimal


@dataclass(frozen=True)
class Coupon:
    code: str
    percent: int


CATALOG = {
    p.id: p
    for p in [
        Product("P01", "Manzanas golden 1 kg", "fruit", Decimal("2.49")),
        Product("P02", "Plátanos de Canarias 1 kg", "fruit", Decimal("2.89")),
        Product("P03", "Naranjas de zumo 2 kg", "fruit", Decimal("3.20")),
        Product("P04", "Tomates pera 1 kg", "vegetables", Decimal("2.15")),
        Product("P05", "Patatas 3 kg", "vegetables", Decimal("3.75")),
        Product("P06", "Leche entera 6 x 1 l", "dairy", Decimal("5.94")),
        Product("P07", "Yogur natural 8 uds", "dairy", Decimal("2.10")),
        Product("P08", "Queso manchego curado 250 g", "dairy", Decimal("4.85")),
        Product("P09", "Pan de pueblo 500 g", "bakery", Decimal("1.95")),
        Product("P10", "Aceite de oliva virgen extra 1 l", "pantry", Decimal("8.99")),
        Product("P11", "Arroz bomba 1 kg", "pantry", Decimal("3.40")),
        Product("P12", "Garbanzos cocidos 400 g", "pantry", Decimal("0.99")),
    ]
}

COUPONS = {
    c.code: c
    for c in [
        Coupon("VERANO10", 10),
        Coupon("FRESCO15", 15),
    ]
}
