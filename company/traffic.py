"""One day of traffic: the customers use the shop.

Run:  make traffic          (or: python -m company.traffic --customers 200)
      make incident         (Bizum is down: all the Bizum payments fail)
"""
from __future__ import annotations

import argparse
import random
import sys
import time

from company.client import accepts_observability, service_name
from company.customers import customers
from company.provider import METHODS, PaymentProvider
from shop import observability
from shop.catalog import CATALOG
from shop.store import Customer, PaymentFailed, Shop


def session(shop: Shop, customer: Customer, rng: random.Random) -> None:
    shop.open_app(customer)
    if rng.random() < 0.10:
        return
    products = rng.sample(sorted(CATALOG), k=rng.randint(1, 4))
    for product_id in products:
        shop.view_product(customer, product_id)
    if rng.random() < 0.35:
        return
    for product_id in products[: rng.randint(1, len(products))]:
        shop.add_to_cart(customer, product_id, rng.randint(1, 3))
    if rng.random() < 0.25:
        return
    shop.start_checkout(customer)
    if rng.random() < 0.45:
        code = rng.choice(["VERANO10", "FRESCO15"])
        if rng.random() < 0.10:
            code = "VERANO25"  # an old coupon, from last year
        if customer.device == "android":
            code = code.lower()  # the keyboard of Android 3.2.0 does not use capital letters
        if shop.apply_coupon(customer, code) is None and rng.random() < 0.70:
            return  # the coupon did not work: the customer leaves
    method = rng.choices(METHODS, weights=[50, 35, 15])[0]
    for _ in range(2):
        card = customer.card_number if method == "card" else None
        try:
            shop.pay(customer, method, card_number=card)
            return
        except PaymentFailed:
            if rng.random() < 0.5:
                return
            method = "card"


def run(n: int = 200, seed: int = 7, progress: bool = False, sink=None, incident: bool = False) -> Shop:
    rng = random.Random(seed)
    provider = PaymentProvider(seed, outage=("bizum",) if incident else ())
    if sink is not None and accepts_observability():
        shop = Shop(provider, observability=sink)
    else:
        shop = Shop(provider)
    people = customers(n)
    start = time.monotonic()
    for i, customer in enumerate(people, 1):
        session(shop, customer, rng)
        if progress:
            print(f"\r  {i}/{n} customers", end="", file=sys.stderr, flush=True)
    if progress:
        print(f"\r  {n}/{n} customers in {time.monotonic() - start:.0f} s. Sending the last events…", file=sys.stderr)
    getattr(shop, "observability", observability).flush()
    return shop


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customers", type=int, default=200)
    parser.add_argument("--incident", action="store_true", help="Bizum is down")
    args = parser.parse_args()
    if observability.SERVICE is None:
        sys.exit("First, do challenge 1: shop/observability.py is not connected to a service.")
    if args.incident:
        print("⚠️  Bizum is down. Nobody in the company knows it yet.")
    shop = run(args.customers, seed=time.time_ns() % 1000 if args.incident else 7, progress=True,
               incident=args.incident)
    target = getattr(shop, "observability", None)
    print(f"The day is complete: {len(shop.orders)} orders. Now look at your dashboard in {service_name(target)}.")


if __name__ == "__main__":
    main()
