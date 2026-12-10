from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from company.client import accepts_observability
from company.customers import customers
from company.provider import PaymentProvider, ProviderError
from shop import observability
from shop.store import Shop


class Recorder:
    """It takes the place of your service during the tests: it keeps what the shop sends."""

    def __init__(self):
        self.events: list[tuple[str, str, dict]] = []
        self.errors: list[tuple[Exception, str, dict]] = []

    def track(self, event, user_id, properties):
        self.events.append((event, user_id, dict(properties)))

    def capture_error(self, error, user_id, properties):
        self.errors.append((error, user_id, dict(properties)))

    def flush(self):
        pass

    def names(self) -> list[str]:
        return [e[0] for e in self.events]

    def first(self, name: str) -> tuple[str, str, dict]:
        found = [e for e in self.events if e[0] == name]
        assert found, f"the shop did not send the event '{name}'"
        return found[0]


@pytest.fixture
def recorder(monkeypatch) -> Recorder:
    r = Recorder()
    for name in ("track", "capture_error", "flush"):
        if hasattr(observability, name):
            monkeypatch.setattr(observability, name, getattr(r, name))
    return r


class FakeProvider(PaymentProvider):
    """A payment provider that fails only with the methods in `failures`."""

    def __init__(self, failures: dict[str, str] | None = None):
        super().__init__()
        self.failures = failures or {}

    def charge(self, customer_id, amount, method, card_number):
        if method in self.failures:
            raise ProviderError(self.failures[method])
        return "tx-test"


@pytest.fixture
def shop(recorder) -> Shop:
    provider = FakeProvider({"bizum": "timeout"})
    if accepts_observability():
        return Shop(provider, observability=recorder)
    return Shop(provider)


@pytest.fixture
def people():
    by_device = {}
    for c in customers(50):
        by_device.setdefault(c.device, c)
    return by_device


def answers() -> dict:
    return json.loads(Path("answers.json").read_text())


def matches(value, expected_hash: str) -> bool:
    if not isinstance(value, str):
        return False
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()[:16] == expected_hash


def evidence(prefix: str) -> list[Path]:
    return [p for p in Path("evidence").glob(f"{prefix}-*") if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp"}]
