"""The observability services of the draw. All have a free plan."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Service:
    name: str
    kind: str
    site: str
    python: str
    docs: str
    errors: str
    free_alerts: bool


SERVICES = [
    Service("PostHog", "product analytics", "https://posthog.com",
            "pip package `posthog`", "https://posthog.com/docs/libraries/python",
            "It has its own function for exceptions.", True),
    Service("Umami", "web analytics (open source)", "https://umami.is",
            "no SDK: HTTP API `/api/send`, with `requests`", "https://umami.is/docs/api/sending-stats",
            "No errors: send them as one more event, with the error data as properties.", False),
    Service("Mixpanel", "product analytics", "https://mixpanel.com",
            "pip package `mixpanel`", "https://docs.mixpanel.com/docs/tracking-methods/sdks/python",
            "No errors: send them as one more event, with the error data as properties.", False),
    Service("Amplitude", "product analytics", "https://amplitude.com",
            "pip package `amplitude-analytics`", "https://amplitude.com/docs/sdks/analytics/python/python-sdk",
            "No errors: send them as one more event, with the error data as properties.", True),
    Service("Better Stack", "logs", "https://betterstack.com/telemetry",
            "pip package `logtail-python` (a handler for `logging`)", "https://betterstack.com/docs/logs/python/",
            "Use the level ERROR and the data of the exception.", False),
    Service("Axiom", "logs and events", "https://axiom.co",
            "pip package `axiom-py`", "https://axiom.co/docs/guides/python",
            "An event is a JSON row: put the error data in the fields.", True),
    Service("Honeycomb", "events and traces", "https://www.honeycomb.io",
            "HTTP Events API, with `requests`", "https://api-docs.honeycomb.io/api/events",
            "An event is a JSON row: put the error data in the fields.", True),
]

BY_NAME = {s.name: s for s in SERVICES}
