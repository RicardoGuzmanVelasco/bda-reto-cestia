"""The payment provider of Cestia. It is an external company: you cannot change it."""
from __future__ import annotations

import random
from decimal import Decimal

METHODS = ("card", "bizum", "paypal")

# Probability of failure and reason, for each method.
_FAILURES = {
    "card": (0.03, "declined"),
    "bizum": (0.42, "timeout"),
    "paypal": (0.06, "cancelled_by_user"),
}


class ProviderError(Exception):
    def __init__(self, reason: str):
        super().__init__(f"The payment failed: {reason}")
        self.reason = reason


class PaymentProvider:
    def __init__(self, seed: int = 1, outage: tuple[str, ...] = ()):
        self._rng = random.Random(seed)
        self._outage = outage

    def charge(self, customer_id: str, amount: Decimal, method: str, card_number: str | None) -> str:
        if method not in METHODS:
            raise ProviderError("unknown_method")
        if method == "card" and not card_number:
            raise ProviderError("missing_card")
        probability, reason = _FAILURES[method]
        if method in self._outage:
            raise ProviderError(reason)
        if self._rng.random() < probability:
            raise ProviderError(reason)
        return f"tx-{self._rng.getrandbits(48):012x}"
