"""Send one test event and one test error to your service.

Run:  make ping
      OBSERVABILITY_SERVICE=Axiom make ping   (after the extra challenge)
"""
from __future__ import annotations

import sys

from company.client import client, service_name
from shop import observability


def main() -> None:
    if observability.SERVICE is None:
        sys.exit("Write the name of your service in SERVICE (shop/observability.py).")
    target = client()
    props = {"device": "terminal", "app_version": "ping"}
    target.track("ping", "ping-user", {**props, "message": "hello"})
    try:
        raise RuntimeError("This is a test error from make ping")
    except RuntimeError as error:
        target.capture_error(error, "ping-user", props)
    target.flush()
    print(f"I sent the event 'ping' and one test error to {service_name(target)}. Look for them in the dashboard.")


if __name__ == "__main__":
    main()
