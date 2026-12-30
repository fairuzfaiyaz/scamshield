import pytest
from fastapi.testclient import TestClient

from app.analyze import analyze
from app.links import find_links, imitated_brand
from app.main import app
from tests.samples import GENUINE, MISSED, SCAMS

client = TestClient(app)


@pytest.mark.parametrize("message", SCAMS)
def test_scams_are_flagged(message):
    assert analyze(message)["level"] in {"medium", "high"}


@pytest.mark.parametrize("message", GENUINE)
def test_genuine_messages_are_not_flagged(message):
    r = analyze(message)
    assert r["level"] in {"none", "low"}, r["signals"]


@pytest.mark.xfail(reason="known gap in the wording rules")
@pytest.mark.parametrize("message", MISSED)
def test_known_misses(message):
    assert analyze(message)["level"] in {"medium", "high"}


@pytest.mark.parametrize("url,brand", [
    ("https://paypal.com.secure-login.net", "PayPal"),
    ("https://arnazon.com", "Amazon"),
    ("https://micros0ft.com", "Microsoft"),
    ("https://netfliix.com", "Netflix"),
    ("https://www.amazon.co.uk/x", None),
    ("https://login.microsoftonline.com", None),
    ("https://amazon.xyz", "Amazon"),
    ("https://startups.com", None),
])
def test_imitated_brand(url, brand):
    assert imitated_brand(find_links(url)[0]) == brand


def test_evidence_positions_match_the_original_text():
    msg = "😀 Hi, it’s urgent: visit https://paypa1.com now"
    r = analyze(msg)
    found = {msg[e["start"]:e["end"]] for s in r["signals"] for e in s["evidence"]}
    assert {"urgent", "https://paypa1.com"} <= found


def test_other_language_is_admitted():
    assert analyze("Su cuenta bancaria fue bloqueada ayer por seguridad")["language_warning"]


def test_odd_input_does_not_crash():
    for msg in ["http://[bad", "a" * 5000, "https://", "....@@@", "http://" * 700, "\u202e http://аррӏе.com"]:
        analyze(msg)


def test_api():
    assert client.post("/check", json={"message": SCAMS[0]}).json()["level"] == "high"
    assert client.post("/check", json={"message": "   "}).status_code == 422
    assert client.post("/check", json={"message": "a" * 5001}).status_code == 422
