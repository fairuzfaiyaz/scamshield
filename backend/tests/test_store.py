"""Database tests. They run when TEST_DATABASE_URL points at an empty, throwaway database."""

import os

import pytest
from fastapi.testclient import TestClient

from app import main, store
from app.analyze import analyze
from app.limits import Limiter
from app.links import hosts_to_block

client = TestClient(main.app)
URL = os.environ.get("TEST_DATABASE_URL")
needs_db = pytest.mark.skipif(not URL, reason="TEST_DATABASE_URL not set")
AUTO = {"X-Automation-Secret": "auto"}
USPS = {"message": "USPS: Your package is on hold: https://usps-redelivery.top/track/881"}


@pytest.fixture
def db(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", URL)
    monkeypatch.setenv("AUTOMATION_SECRET", "auto")
    monkeypatch.setattr(main, "report_limiter", Limiter(per_hour=100))
    monkeypatch.setattr(store, "_bad", (0.0, frozenset()))
    with store._connect() as conn:
        conn.execute("TRUNCATE reports, bad_sites")


def test_everything_is_off_without_a_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert client.post("/check", json=USPS).json()["report"] is None
    assert client.post("/report", json=USPS).status_code == 503


def test_a_broken_database_does_not_stop_checks(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://nobody@127.0.0.1:1/none")
    monkeypatch.setattr(store, "_bad", (0.0, frozenset()))
    assert client.post("/check", json=USPS).json()["level"] == "high"
    assert client.get("/reports").status_code == 503


@pytest.mark.parametrize("sent", [None, "", "wrong"])
@pytest.mark.parametrize("configured", ["", "auto"])
def test_automation_needs_the_secret(monkeypatch, sent, configured):
    monkeypatch.setenv("AUTOMATION_SECRET", configured)
    headers = {} if sent is None else {"X-Automation-Secret": sent}
    assert client.get("/automation/weekly", headers=headers).status_code == 403


def test_genuine_sites_are_never_named_in_a_report():
    assert analyze("You won a prize! https://example.com")["report"] == {"kind": "Fake prize", "site": None}
    assert analyze(USPS["message"])["report"] == {"kind": "Pretending to be a company", "site": "usps-redelivery.top"}


def test_feed_skips_shared_sites():
    feed = ["https://www.evil-shop.net/a", "https://docs.google.com/forms/x", "https://bit.ly/abc", "", "junk"]
    assert hosts_to_block(feed) == {"evil-shop.net"}


@needs_db
def test_reports_are_counted_and_messages_are_not_stored(db):
    client.post("/report", json=USPS)
    assert client.get("/reports").json()["sites"] == []  # one report isn't enough to name a site
    client.post("/report", json=USPS)
    out = client.get("/reports").json()
    assert out["total"] == 2 and out["sites"] == [{"name": "usps-redelivery.top", "count": 2}]
    with store._connect() as conn:
        assert "881" not in str(conn.execute("SELECT kind, site FROM reports").fetchall())
    assert client.get("/automation/weekly", headers=AUTO).json()["total"] == 2


@needs_db
def test_bad_links_change_the_result(db):
    msg = {"message": "Look at this https://evil-shop.net/sale"}
    assert client.post("/check", json=msg).json()["level"] == "none"
    res = client.post("/automation/bad-links", json={"urls": ["http://www.evil-shop.net/x"]}, headers=AUTO)
    assert res.json() == {"received": 1, "saved": 1, "total": 1}
    out = client.post("/check", json=msg).json()
    assert out["level"] == "high" and out["report"]["site"] == "evil-shop.net"
    assert client.post("/automation/bad-links", json={"urls": []}, headers=AUTO).status_code == 422
