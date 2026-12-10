"""The draw: each person gets one observability service, at random.

The result depends only on your GitHub user. If you run it again, you get the same service.

Run:  make draw                 (in Codespaces)
      make draw USER=your-login (on your computer)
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
    args = parser.parse_args()

    if args.logins:
        for login in args.logins:
            print(f"{login:<24} {draw(login).name}")
        return

    login = args.user or github_login()
    if not login:
        sys.exit("I cannot find your GitHub user. Run: make draw USER=your-login")
    service = draw(login)
    ASSIGNMENT.write_text(json.dumps({"login": login, "service": service.name}, indent=2) + "\n")
    print(f"""
  🎲  {login}, your service is:  {service.name}  ({service.kind})

      Sign up (free plan):  {service.site}
      From Python:          {service.python}
      Documentation:        {service.docs}
      Errors:               {service.errors}

  The result is in assignment.json. Commit this file.
""")


if __name__ == "__main__":
    main()
