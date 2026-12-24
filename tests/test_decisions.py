"""Creator login, the Strategy Lab luck test and the plain-English rule validator."""

import numpy as np
import pytest
import pandas as pd

from sharkfin import ai, builder, store


def test_creator_only_for_listed_emails(monkeypatch):
    monkeypatch.setattr(store, "_section", lambda name: {"creators": ["Owner@Example.com"]} if name == "auth" else {})
    assert store.is_creator(store.Identity("cloud", "u1", "owner@example.com"))
    assert not store.is_creator(store.Identity("cloud", "u2", "someone@example.com"))
    assert not store.is_creator(store.Identity("guest"))
    assert store.is_creator(store.Identity("local"))


def test_luck_test_separates_skill_from_chance():
    rng = np.random.default_rng(1)
    r = pd.Series(rng.normal(0.0004, 0.015, 2500))
    perfect = float(np.prod(1 + r.clip(lower=0)) - 1)  # holding only on up days: impossible by chance
    assert builder.luck_test(r, 0.5, 2, perfect) < 0.01
    assert builder.luck_test(r, 0.5, 20, -0.9) > 0.95
    assert np.isnan(builder.luck_test(r, 1.0, 20, 0.1))


def test_rules_validator_drops_unknowns_and_clamps():
    raw = {"logic": "ALL", "entry": [
        {"indicator": "RSI", "n": 1, "condition": "is below", "compare_with": "Value", "compare_n": None, "value": 30,
         "lookback": 5},
        {"indicator": "Moon phase", "n": 3, "condition": "is above", "compare_with": "Value", "compare_n": None,
         "value": 1, "lookback": 5},
        {"indicator": "Price", "n": None, "condition": "is above", "compare_with": "SMA", "compare_n": 200, "value": 0,
         "lookback": 5}],
        "exit": [], "stop": 80, "trail": 0, "target": 0, "max_days": -3, "market_filter": True}
    s = ai.to_strategy(raw, builder.INDICATORS, builder.OPS)
    assert [c["ind"] for c in s["entry"]] == ["RSI", "Price"]
    assert s["entry"][0]["n"] == 2 and s["entry"][1]["rn"] == 200 and s["entry"][1]["n"] is None
    assert s["stop"] == 50 and s["max_days"] == 0 and s["market_filter"]
    assert builder.describe_strategy(s) if hasattr(builder, "describe_strategy") else True


def test_dcf_scenarios_and_exit_multiple():
    from sharkfin import valuation
    plain = valuation.dcf(100.0, 0.08, 0.09, 0.025, 0.0, 10.0)
    with_exit = valuation.dcf(100.0, 0.08, 0.09, 0.025, 0.0, 10.0, exit_multiple=10.0)
    assert with_exit.value_per_share < plain.value_per_share  # 10x is below the Gordon multiple at 9% / 2.5%
    sc = valuation.dcf_scenarios(100.0, 0.08, 0.09, 0.025, 0.0, 10.0, 5, 18.0)
    assert sc["Bear"].value_per_share < sc["Base"].value_per_share < sc["Bull"].value_per_share
    assert sc["Weighted"] == pytest.approx(0.25 * sc["Bear"].value_per_share + 0.5 * sc["Base"].value_per_share
                                           + 0.25 * sc["Bull"].value_per_share)
    assert 8 <= valuation.exit_multiple("Technology") <= 30


def test_implied_jump_sd():
    from sharkfin import forecasting
    sd = forecasting.implied_jump_sd(0.06, 3, 0.0001)
    assert 0.06 < sd < 0.08  # a 6% straddle is about a 7.5% standard deviation, minus two ordinary days
    assert np.isnan(forecasting.implied_jump_sd(0.01, 20, 0.0004))  # options price no more than ordinary days


def test_forecast_log_grades(monkeypatch, tmp_path):
    from sharkfin import forecast_log
    from tests import fakes
    fakes.install(monkeypatch)
    monkeypatch.setattr(store, "supabase_config", lambda: None)
    monkeypatch.chdir(tmp_path)
    h = fakes.history("AAPL")
    d0 = h.index[-30]
    rows = [{"symbol": "AAPL", "horizon": 5, "made": str(d0.date()), "due": str(h.index[-25].date()),
             "price": float(h["Close"].iloc[-30]), "low80": 0.0, "high80": 1e9, "middle": 1.0, "prob_up": 0.6,
             "report_day": None, "drawn_sd": 0.05, "options_sd": None}]
    g = forecast_log.graded(rows)
    assert len(g) == 1 and bool(g["In 8-in-10 range"].iloc[0])
    assert forecast_log.summary(g)["in_range"] == 1.0


def test_events_tagging_and_fda():
    from sharkfin import events
    arts = [{"title": "Acme sets PDUFA target action date of March 3, 2027 for its lead drug", "summary": "",
             "link": "x", "published": pd.Timestamp.now(tz="UTC")},
            {"title": "Rocket maker wins $500M launch contract", "summary": "", "link": "y",
             "published": pd.Timestamp.now(tz="UTC")}]
    assert events.pdufa_dates(arts, pd.Timestamp("2026-12-01")) == [pd.Timestamp("2027-03-03")]
    assert [a["kind"] for a in events.recent(arts)] == ["FDA decision", "Launch or product"]
    m = events.fda_move(5e10)
    assert 0.5 < m["p_approve"] < 1 and m["reject"] < 0
    j = events.fda_jumps(5e10, 2000)
    assert len(j) == 2000 and (j < 0).any() and (j > 0).any()


def test_important_filings_picks_big_8ks(monkeypatch):
    from sharkfin import data
    now = pd.Timestamp.now().normalize()
    f = pd.DataFrame({"form": ["8-K", "8-K", "8-K"], "filed": [now, now, now - pd.Timedelta(days=60)],
                      "what": ["Earnings results", "Material agreement, Executive/director change", "Restatement"],
                      "url": ["a", "b", "c"], "source": "SEC EDGAR"})
    monkeypatch.setattr(data, "sec_filings", lambda s, forms=("8-K",), limit=20: f)
    out = data.important_filings("ACME", 14)
    assert [o["link"] for o in out] == ["b"]


def test_stress_test_and_warnings():
    from sharkfin import portfolio
    idx = pd.bdate_range("2007-01-01", "2023-01-01")
    spy = pd.Series(np.linspace(100, 300, len(idx)), index=idx)
    spy.loc["2020-02-19":"2020-03-23"] = np.linspace(200, 140, len(spy.loc["2020-02-19":"2020-03-23"]))
    old = spy * 2
    st_ = portfolio.stress_test(pd.Series({"OLD": 0.5, "NEW": 0.5}), {"OLD": old, "NEW": spy.loc["2021":]}, spy,
                                pd.Series({"NEW": 2.0}))
    covid = st_.set_index("Crisis").loc["2020 Covid crash"]
    assert covid["S&P 500"] == pytest.approx(-0.3, abs=0.01)
    assert covid["Your mix"] == pytest.approx(0.5 * -0.3 + 0.5 * -0.6, abs=0.02) and covid["Estimated from beta"] == "NEW"
    w = portfolio.exposure_warnings(pd.Series({"A": 0.6, "B": 0.4}), pd.Series({"A": "Tech", "B": "Tech"}), beta=1.5)
    assert len(w) == 3


def test_user_theme_gets_a_radar_reading(price_panel):
    from sharkfin import speculation as sp
    t = sp.user_theme({"name": "My idea", "tickers": list(price_panel.columns[:4]), "note": "x"})
    plays, themes = sp.radar(price_panel, None, [t])
    assert themes["key"].tolist() == [t.key] and len(plays) == 4
    assert sp.user_theme({"name": "", "tickers": ["A"]}) is None


def test_cloud_cache_round_trip_and_rejects_tampering(monkeypatch, tmp_path):
    from sharkfin import data
    saved = {}
    monkeypatch.setattr(store, "supabase_config", lambda: ("https://x.supabase.co", "secret-key"))
    monkeypatch.setattr(store, "_cloud_write", lambda name, uid, rows: saved.__setitem__((name, uid), rows))
    monkeypatch.setattr(store, "_cloud_read", lambda name, uid: saved.get((name, uid), []))
    monkeypatch.setattr(data, "CALL_DIR", tmp_path)
    key = ("scan", (1, 2), ())
    data._cloud_save(key, 1e12, pd.DataFrame({"a": [1, 2]}))
    hit = data._cloud_load(key, 1e13)
    assert hit is not None and hit[1]["a"].tolist() == [1, 2]
    (k, rows), = saved.items()
    rows[0]["sig"] = "0" * 64
    assert data._cloud_load(key, 1e13) is None
