"""Daily alerts: what each user's notification says, and that nothing is sent when there's nothing to say."""

import pandas as pd
import pytest

from sharkfin import alerts, store, threat

DAY = pd.Timestamp("2026-11-30")
SIG = {"dive": ["AAPL"],
       "dive_table": pd.DataFrame({"Signal": [True, False], "Sell signal": [False, True]}, index=["AAPL", "TSLA"]),
       "generals": {"decided": DAY, "asof": DAY, "on": True, "generals": ["NVDA", "MSFT", "AAPL"]}}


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


def test_compose_signals_exits_and_threat(monkeypatch):
    monkeypatch.setattr(alerts, "portfolio_threat", lambda rows: _th("HIGH", 60))
    title, body, prio, level = alerts.compose({"topic": "x"}, [{"symbol": "tsla", "shares": 1}, {"symbol": "MSFT", "shares": 1}],
                                              SIG, "MEDIUM")
    assert "1 signal" in title and prio == "high" and level == "HIGH"
    assert "Dive Zone buys: AAPL" in body and "Three Generals for next month: hold NVDA, MSFT, AAPL" in body
    assert "TSLA (Dive Zone exit)" in body and "MSFT (" not in body
    assert "MEDIUM -> HIGH" in body


def test_threat_only_when_it_rises_or_is_high():
    assert alerts.threat_line(_th("MEDIUM", 30), "MEDIUM") == (None, False)
    assert alerts.threat_line(_th("LOW", 5), None) == (None, False)
    line, urgent = alerts.threat_line(_th("MEDIUM", 30), "LOW")
    assert "LOW -> MEDIUM" in line and not urgent


def test_quiet_day_sends_nothing(monkeypatch):
    monkeypatch.setattr(alerts, "portfolio_threat", lambda rows: _th("LOW", 0))
    _, body, _, level = alerts.compose({"signals": False}, [{"symbol": "AAPL", "shares": 1}],
                                       {"dive": [], "generals": {}}, "LOW")
    assert body == "" and level == "LOW"


def test_run_sends_per_user_and_saves_state(monkeypatch):
    monkeypatch.setenv("NTFY_TOPIC", "sharkfin-owner-topic-123")
    monkeypatch.setattr(alerts, "todays_signals", lambda: SIG)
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
    assert topics == ["sharkfin-owner-topic-123", "sharkfin-user-one-topic"]
    assert sent[1][2] == "high" and "LOW -> HIGH" in sent[1][1]
    assert saved == [("alert_state", [{"level": "HIGH", "shark_month": None}], "u1")]


def test_send_refuses_bad_topic(monkeypatch):
    monkeypatch.setattr(alerts.requests, "post", lambda *a, **k: pytest.fail("should not post"))
    assert alerts.send("bad", "t", "b") is False


def test_compose_adds_own_strategy_earnings_and_shark(monkeypatch):
    monkeypatch.setattr(alerts, "portfolio_threat", lambda rows: None)
    monkeypatch.setattr(alerts, "upcoming_reports", lambda symbols, days=1: ["TSLA (Thu Jan 22)"])
    monkeypatch.setattr(alerts, "strategy_lines", lambda s, syms: ["Your strategy says buy: " + ", ".join(syms)] if s else [])
    _, body, _, _ = alerts.compose({"signals": False}, [{"symbol": "TSLA", "shares": 1}], {}, None, ["AMD"],
                                   {"entry": [1]}, "Shark list for 2027-01: joined AMD")
    assert "Your strategy says buy: TSLA, AMD" in body
    assert "Reporting earnings soon: TSLA (Thu Jan 22)" in body and "joined AMD" in body
    _, body, _, _ = alerts.compose({"signals": False, "mine": False, "earnings": False, "shark": False},
                                   [{"symbol": "TSLA", "shares": 1}], {}, None, ["AMD"], {"entry": [1]}, "x")
    assert body == ""


def test_generals_line_only_on_its_check_day():
    g = dict(SIG["generals"])
    assert "hold NVDA" in alerts.generals_line(g)
    assert alerts.generals_line({**g, "asof": DAY + pd.Timedelta(days=1)}) is None
    assert "switch off" in alerts.generals_line({**g, "on": False})
    assert alerts.generals_line({}) is None
