"""Find the object that sends to the service, before and after the extra challenge."""
from __future__ import annotations

import inspect

from shop import observability
from shop.store import Shop


def client():
    """Before the extra challenge: the module. After it: the object that create() gives."""
    return observability.create() if hasattr(observability, "create") else observability


def accepts_observability() -> bool:
    return "observability" in inspect.signature(Shop).parameters


def service_name(target) -> str:
    return getattr(target, "service", None) or observability.SERVICE
