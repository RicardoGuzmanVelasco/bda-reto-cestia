import json
import re
from pathlib import Path

import pytest

from company.services import BY_NAME
from tests.conftest import evidence

STATUSES = ("done", "skipped", "done with my second service")


def text() -> str:
    return Path("ALERTS.md").read_text()


@pytest.fixture
def alerts() -> dict:
    found = dict(re.findall(r"^(Status|Service):\s*(.+?)\s*$", text(), re.M))
    if "TODO" in text() or found.get("Status", "").lower() not in STATUSES:
        pytest.skip("first complete ALERTS.md")
    return found


@pytest.fixture(scope="module")
def assignment() -> dict:
    path = Path("assignment.json")
    if not path.exists():
        pytest.skip("first run make draw")
    return json.loads(path.read_text())


def test_alerts_file_complete():
    assert "TODO" not in text(), "ALERTS.md: write all the TODO (write — if a line does not apply)"
    status = dict(re.findall(r"^(Status):\s*(.+?)\s*$", text(), re.M)).get("Status", "")
    assert status.lower() in STATUSES, f"Status must be one of: {', '.join(STATUSES)}"


def test_skip_only_without_free_alerts(alerts, assignment):
    first = BY_NAME[assignment["service"]]
    if alerts["Status"].lower() != "done":
        assert not first.free_alerts, f"{first.name} has alerts in the free plan: do the challenge"


def test_the_service(alerts, assignment):
    status = alerts["Status"].lower()
    if status == "skipped":
        pytest.skip("you skipped the alert")
    expected = assignment["service"] if status == "done" else assignment.get("second_service")
    assert expected, "first do the extra challenge (make draw-second)"
    assert alerts.get("Service", "").strip().lower() == expected.lower(), f"Service must be {expected}"


def test_evidence(alerts):
    if alerts["Status"].lower() == "skipped":
        pytest.skip("you skipped the alert")
    assert evidence("6"), "put a screenshot of the alert that you received in evidence/ (name: 6-…png)"
