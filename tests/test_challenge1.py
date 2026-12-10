import json
import os
import re
import socket
import subprocess
import time
from pathlib import Path

import pytest

from company.client import client
from company.draw import draw
from company.services import BY_NAME
from shop import observability
from tests.conftest import evidence


def test_draw_done():
    path = Path("assignment.json")
    assert path.exists(), "run make draw"
    a = json.loads(path.read_text())
    assert a["service"] == draw(a["login"]).name, "assignment.json does not match the draw: run make draw again"
    if os.environ.get("GITHUB_USER"):
        assert a["login"].lower() == os.environ["GITHUB_USER"].lower(), "the draw must use your GitHub user"


def test_service_is_the_drawn_one():
    a = json.loads(Path("assignment.json").read_text())
    assert observability.SERVICE in BY_NAME, "write the name of your service in SERVICE"
    assert observability.SERVICE == a["service"], f"your service is {a['service']}, not {observability.SERVICE}"


def test_no_keys_in_the_repository():
    assert ".env" in Path(".gitignore").read_text().split(), ".env must be in .gitignore"
    tracked = subprocess.run(["git", "ls-files", ".env"], capture_output=True, text=True).stdout.strip()
    assert not tracked, ".env is in git: remove it (git rm --cached .env) and change your key"
    code = Path("shop/observability.py").read_text()
    assert not re.search(r"""["'][A-Za-z0-9_\-]{24,}["']""", code), \
        "it looks like there is a key in the code: read it from an environment variable"


def test_the_shop_does_not_fail_when_the_service_is_down(monkeypatch):
    def down(*args, **kwargs):
        raise OSError("the network is down (test)")

    monkeypatch.setattr(socket.socket, "connect", down)
    monkeypatch.setattr(socket, "getaddrinfo", down)
    target = client()
    start = time.monotonic()
    target.track("test_network_down", "test-user", {"device": "test", "app_version": "test"})
    target.capture_error(RuntimeError("test"), "test-user", {"device": "test", "app_version": "test"})
    assert time.monotonic() - start < 3, "without network, track and capture_error must not block the shop"


def test_evidence():
    assert evidence("1"), "put a screenshot of the event 'ping' in your service in evidence/ (name: 1-…png)"
