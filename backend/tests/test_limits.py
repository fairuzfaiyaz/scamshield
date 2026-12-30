import pytest
from fastapi.testclient import TestClient

from app import ai, main
from app.limits import DAY, HOUR, Limiter, visitor_key

client = TestClient(main.app)


def test_each_visitor_has_their_own_limit():
    now = [0.0]
    lim = Limiter(per_hour=2, everyone_per_day=100, clock=lambda: now[0])
    assert [lim.allow("a") for _ in range(3)] == [True, True, False]
    assert lim.allow("b")
    now[0] = HOUR + 1
    assert lim.allow("a")
    assert set(lim.visitors) == {"a"}


def test_everyone_shares_a_daily_limit():
    now = [0.0]
    lim = Limiter(per_hour=5, everyone_per_day=2, clock=lambda: now[0])
    assert [lim.allow(v) for v in "abc"] == [True, True, False]
    now[0] = DAY + 1
    assert lim.allow("c")


def test_visitor_key():
    assert visitor_key("203.0.113.9") == "203.0.113.9"
    assert visitor_key("2001:db8::1") == visitor_key("2001:db8::ffff")
    assert visitor_key("nonsense") == "unknown"


@pytest.mark.parametrize("path", ["/check", "/ai-check"])
def test_only_the_website_may_call(monkeypatch, path):
    monkeypatch.setenv("PROXY_SECRET", "right")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    body = {"message": "hello"}
    assert client.post(path, json=body).status_code == 403
    assert client.post(path, json=body, headers={"X-Proxy-Secret": "wrong"}).status_code == 403
    assert client.post(path, json=body, headers={"X-Proxy-Secret": "right"}).status_code != 403
    assert client.get("/health").status_code == 200


def test_ai_check_stops_at_the_limit(monkeypatch):
    async def fake(text):
        return {"verdict": "no_signs", "reasons": []}

    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setattr(ai, "second_opinion", fake)
    monkeypatch.setattr(main, "limiter", Limiter(per_hour=1))
    ask = lambda ip: client.post("/ai-check", json={"message": "hi"}, headers={"X-Visitor-IP": ip})
    assert ask("203.0.113.1").status_code == 200
    assert (ask("203.0.113.1").status_code, ask("203.0.113.1").json()["detail"]) == (429, "limit")
    assert ask("203.0.113.2").status_code == 200
