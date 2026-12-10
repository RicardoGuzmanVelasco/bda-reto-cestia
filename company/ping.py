"""Send one test event and one test error to your service.

Run:  make ping
"""
from __future__ import annotations

import sys

from shop import observability


def main() -> None:
    if observability.SERVICE is None:
        sys.exit("Write the name of your service in SERVICE (shop/observability.py).")
    observability.track("ping", "ping-user", {"device": "terminal", "app_version": "ping", "message": "hello"})
    try:
        raise RuntimeError("This is a test error from make ping")
    except RuntimeError as error:
        observability.capture_error(error, "ping-user", {"device": "terminal", "app_version": "ping"})
    observability.flush()
    print(f"I sent the event 'ping' and one test error to {observability.SERVICE}. Look for them in the dashboard.")


if __name__ == "__main__":
    main()
