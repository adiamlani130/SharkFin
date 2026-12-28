"""Daily alerts: what each user's notification says, and that nothing is sent when there's nothing to say."""

import pytest

from sharkfin import alerts, store, threat

def _th(level, score):
    return threat.Threat(score, level, [{"name": "One stock too big", "points": score, "max": 15, "detail": "TSLA is 60%"}])


def test_topics():
    t = alerts.new_topic()
    assert alerts.valid_topic(t) and t != alerts.new_topic()
    assert not alerts.valid_topic("short") and not alerts.valid_topic("has spaces in it here!!")


@pytest.fixture(autouse=True)
def _no_earnings_lookup(monkeypatch):
    monkeypatch.setattr(alerts, "upcoming_reports", lambda symbols, days=1: [])
    monkeypatch.setattr(alerts, "shark_line", lambda seen: None)
    monkeypatch.setattr(alerts, "latest_shark_month", lambda: None)


def test_compose_threat(monkeypatch):
    monkeypatch.setattr(alerts, "portfolio_threat", lambda rows: _th("HIGH", 60))
    title, body, prio, level = alerts.compose({"topic": "x"}, [{"symbol": "tsla", "shares": 1}], "MEDIUM")
    assert title == "SharkFin after the close" and prio == "high" and level == "HIGH"
    assert "MEDIUM -> HIGH" in body and "Dive Zone" not in body and "Breakout" not in body


def test_threat_only_when_it_rises_or_is_high():
    assert alerts.threat_line(_th("MEDIUM", 30), "MEDIUM") == (None, False)
    assert alerts.threat_line(_th("LOW", 5), None) == (None, False)
    line, urgent = alerts.threat_line(_th("MEDIUM", 30), "LOW")
    assert "LOW -> MEDIUM" in line and not urgent


def test_quiet_day_sends_nothing(monkeypatch):
    monkeypatch.setattr(alerts, "portfolio_threat", lambda rows: _th("LOW", 0))
    _, body, _, level = alerts.compose({}, [{"symbol": "AAPL", "shares": 1}], "LOW")
    assert body == "" and level == "LOW"


def test_run_sends_per_user_and_saves_state(monkeypatch):
    monkeypatch.setattr(alerts, "portfolio_threat", lambda rows: _th("HIGH", 70))
    monkeypatch.setattr(store, "supabase_config", lambda: ("https://x.supabase.co", "k"))
    lists = {"alerts": {"u1": [{"topic": "sharkfin-user-one-topic"}], "u2": [{"topic": "bad"}]},
             "alert_state": {"u1": [{"level": "LOW"}]}}
    monkeypatch.setattr(store, "cloud_all", lambda name: lists[name])
    monkeypatch.setattr(store, "load", lambda name, who: [{"symbol": "TSLA", "shares": 2}])
    saved, sent = [], []
    monkeypatch.setattr(store, "save", lambda name, rows, who: saved.append((name, rows, who.user_id)))
    monkeypatch.setattr(alerts, "send", lambda topic, title, body, prio="default", tags="": sent.append((topic, body, prio)) or True)
    alerts.run()
    topics = [t for t, _, _ in sent]
    assert topics == ["sharkfin-user-one-topic"]
    assert sent[0][2] == "high" and "LOW -> HIGH" in sent[0][1]
    assert saved == [("alert_state", [{"level": "HIGH", "shark_month": None}], "u1")]


def test_send_refuses_bad_topic(monkeypatch):
    monkeypatch.setattr(alerts.requests, "post", lambda *a, **k: pytest.fail("should not post"))
    assert alerts.send("bad", "t", "b") is False


def test_compose_adds_own_strategy_earnings_and_shark(monkeypatch):
    monkeypatch.setattr(alerts, "portfolio_threat", lambda rows: None)
    monkeypatch.setattr(alerts, "upcoming_reports", lambda symbols, days=1: ["TSLA (Thu Jan 22)"])
    monkeypatch.setattr(alerts, "strategy_lines", lambda s, syms: ["Your strategy says buy: " + ", ".join(syms)] if s else [])
    _, body, _, _ = alerts.compose({}, [{"symbol": "TSLA", "shares": 1}], None, ["AMD"],
                                   {"entry": [1]}, "Shark list for 2027-01: joined AMD")
    assert "Your strategy says buy: TSLA, AMD" in body
    assert "Reporting earnings soon: TSLA (Thu Jan 22)" in body and "joined AMD" in body
    _, body, _, _ = alerts.compose({"mine": False, "earnings": False, "shark": False},
                                   [{"symbol": "TSLA", "shares": 1}], None, ["AMD"], {"entry": [1]}, "x")
    assert body == ""
