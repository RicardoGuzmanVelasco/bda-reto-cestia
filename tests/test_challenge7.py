"""Extra challenge · Change of provider."""
import inspect
import json
import re
import socket
import time
from pathlib import Path

import pytest

from company.draw import second_draw
from shop import observability, store
from tests.conftest import FakeProvider, Recorder, evidence


@pytest.fixture(scope="module")
def assignment():
    path = Path("assignment.json")
    a = json.loads(path.read_text()) if path.exists() else {}
    if "second_service" not in a:
        pytest.skip("Extra challenge: to start it, run make draw-second")
    return a


@pytest.fixture(scope="module")
def adapters(assignment):
    base = getattr(observability, "Observability", None)
    assert inspect.isclass(base), "write the abstract class Observability in shop/observability.py"
    found, pending = {}, list(base.__subclasses__())
    while pending:
        cls = pending.pop()
        pending.extend(cls.__subclasses__())
        if not inspect.isabstract(cls) and getattr(cls, "service", None):
            found[cls.service] = cls
    return found


def test_draw(assignment):
    assert assignment["second_service"] == second_draw(assignment["login"]).name, "run make draw-second again"


def test_the_abstraction(adapters):
    base = observability.Observability
    assert inspect.isabstract(base), "Observability must be abstract (ABC, @abstractmethod)"
    missing = {"track", "capture_error", "flush"} - set(base.__abstractmethods__)
    assert not missing, f"these methods must be abstract in Observability: {sorted(missing)}"


def test_one_adapter_for_each_service(assignment, adapters):
    for name in (assignment["service"], assignment["second_service"]):
        assert name in adapters, f"there is no subclass of Observability with service = {name!r}"


def test_the_factory(assignment, adapters, monkeypatch):
    assert hasattr(observability, "create"), "write the function create(service=None) -> Observability"
    first, second = assignment["service"], assignment["second_service"]
    assert isinstance(observability.create(first), adapters[first])
    assert isinstance(observability.create(second), adapters[second])
    monkeypatch.setenv("OBSERVABILITY_SERVICE", second)
    assert isinstance(observability.create(), adapters[second]), "create() must read OBSERVABILITY_SERVICE"
    monkeypatch.delenv("OBSERVABILITY_SERVICE")
    assert isinstance(observability.create(), adapters[first]), "without OBSERVABILITY_SERVICE, use SERVICE"
    with pytest.raises(Exception):
        observability.create("A service that does not exist")


def test_the_shop_does_not_know_the_service(adapters):
    code = Path("shop/store.py").read_text()
    assert not re.search(r"(?<!self\.)\bobservability\.(track|capture_error|flush)\(", code), \
        "the shop must use its object (self.observability), not the module"
    assert "observability" in inspect.signature(store.Shop).parameters, \
        "the shop must receive the object: Shop(provider=None, observability=None)"
    assert isinstance(store.Shop().observability, observability.Observability), \
        "without an argument, the shop uses create()"

    recorder = Recorder()  # it is not a subclass: the shop must not need the concrete class
    customer = store.Customer("u1", "Ana", "ana@example.com", "web", "web-2026.11", "4" * 16)
    store.Shop(FakeProvider(), observability=recorder).open_app(customer)
    assert recorder.names() == ["app_opened"], "the shop must send the events to the object that it receives"


def test_both_survive_without_network(assignment, monkeypatch):
    clients = [observability.create(assignment["service"]), observability.create(assignment["second_service"])]

    def down(*args, **kwargs):
        raise OSError("the network is down (test)")

    monkeypatch.setattr(socket.socket, "connect", down)
    monkeypatch.setattr(socket, "getaddrinfo", down)
    for client in clients:
        start = time.monotonic()
        client.track("test_network_down", "test-user", {"device": "test", "app_version": "test"})
        client.capture_error(RuntimeError("test"), "test-user", {"device": "test", "app_version": "test"})
        assert time.monotonic() - start < 3, f"{type(client).__name__} blocks the shop without network"


def test_evidence(assignment):
    assert evidence("7"), "put a screenshot of the second service with the traffic in evidence/ (name: 7-…png)"
