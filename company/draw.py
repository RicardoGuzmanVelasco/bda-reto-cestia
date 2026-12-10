"""The draw: each person gets one observability service, at random.

The result depends only on your GitHub user. If you run it again, you get the same service.

Run:  make draw                 (in Codespaces)
      make draw USER=your-login (on your computer)
      make draw-second          (extra challenge: your second service)
Teacher:  python -m company.draw --for login1 login2 …
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from company.services import SERVICES, Service

SALT = "bda-cestia-2026"
ASSIGNMENT = Path("assignment.json")


def draw(login: str) -> Service:
    digest = hashlib.sha256(f"{SALT}:{login.strip().lower()}".encode()).digest()
    return SERVICES[int.from_bytes(digest[:8], "big") % len(SERVICES)]


def second_draw(login: str) -> Service:
    """A second service, different from the first one, with alerts in its free plan."""
    rest = [s for s in SERVICES if s.free_alerts and s != draw(login)]
    digest = hashlib.sha256(f"{SALT}:second:{login.strip().lower()}".encode()).digest()
    return rest[int.from_bytes(digest[:8], "big") % len(rest)]


def show(login: str, service: Service) -> None:
    print(f"""
  🎲  {login}, your service is:  {service.name}  ({service.kind})

      Sign up (free plan):  {service.site}
      From Python:          {service.python}
      Documentation:        {service.docs}
      Errors:               {service.errors}
      Alerts (challenge 6): {"in the free plan" if service.free_alerts else "NOT in the free plan: read challenge 6"}

  The result is in assignment.json. Commit this file.
""")


def github_login() -> str | None:
    if os.environ.get("GITHUB_USER"):
        return os.environ["GITHUB_USER"]
    try:
        out = subprocess.run(["gh", "api", "user", "-q", ".login"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--user", help="your GitHub login (if it is not found automatically)")
    parser.add_argument("--for", dest="logins", nargs="+", help="show the draw of these logins")
    parser.add_argument("--second", action="store_true", help="draw your second service (extra challenge)")
    args = parser.parse_args()

    if args.logins:
        for login in args.logins:
            print(f"{login:<24} {draw(login).name:<14} {second_draw(login).name}")
        return

    if args.second:
        if not ASSIGNMENT.exists():
            sys.exit("First, run make draw.")
        assignment = json.loads(ASSIGNMENT.read_text())
        service = second_draw(assignment["login"])
        assignment["second_service"] = service.name
        ASSIGNMENT.write_text(json.dumps(assignment, indent=2) + "\n")
        show(assignment["login"], service)
        return

    login = args.user or github_login()
    if not login:
        sys.exit("I cannot find your GitHub user. Run: make draw USER=your-login")
    service = draw(login)
    ASSIGNMENT.write_text(json.dumps({"login": login, "service": service.name}, indent=2) + "\n")
    show(login, service)


if __name__ == "__main__":
    main()
