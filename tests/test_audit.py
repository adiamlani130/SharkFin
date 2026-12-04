"""Dec 2026 audit: the strategies the app shows (Dive Zone, Tech Breakout Rider, Speculation Radar) checked end to
end for look-ahead, and the live readings checked against the backtest's own signals.

The main guard here is a "change the future" test: scramble every price after some day, rerun, and nothing up to
that day may move. It catches any later bar leaking into a decision, wherever in the code it hides."""

import numpy as np
import pandas as pd
import pytest

from sharkfin import breakout_rider, leader_dip, speculation, swing_engine


def _panel(n=700, k=30, seed=3, start="2019-01-02"):
    """OHLC panel with momentum and sharp dips, so both strategies trade often."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=n)
    drift = np.linspace(-0.0004, 0.0015, k)
    r = rng.normal(0.0004, 0.011, (n, 1)) + drift + rng.normal(0, 0.018, (n, k))
    r[rng.random((n, k)) < 0.03] -= 0.06  # sudden drops: RSI(2) dives
    c = 100 * np.exp(np.cumsum(r, axis=0))
    o = c * np.exp(rng.normal(0, 0.006, (n, k)))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.008, (n, k))))
    lo = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.008, (n, k))))
    cols = [f"S{i:02d}" for i in range(k)]
    f = lambda x: pd.DataFrame(x, index=idx, columns=cols)
    mkt = pd.Series(300 * np.exp(np.cumsum(rng.normal(0.0005, 0.009, n))), index=idx)
    return {"Open": f(o), "High": f(h), "Low": f(lo), "Close": f(c)}, mkt


def _scramble_after(ohlc: dict, mkt: pd.Series, day, seed=99):
    """Same history up to ``day``; every later bar replaced by an unrelated random path."""
    rng = np.random.default_rng(seed)
    later = ohlc["Close"].index > day
    shock = np.exp(np.cumsum(rng.normal(0, 0.05, (later.sum(), ohlc["Close"].shape[1])), axis=0))
    out = {}
    for f, x in ohlc.items():
        y = x.copy()
        y.loc[later] = y.loc[later].to_numpy() * shock
        out[f] = y
    m = mkt.copy()
    m.loc[later] = m.loc[later].to_numpy() * np.exp(np.cumsum(rng.normal(0, 0.05, later.sum())))
    return out, m


def _bought_by(tr: pd.DataFrame, day) -> pd.DataFrame:
    """Trades entered by ``day`` (sorted: trades bought the same day are listed in the order they later sold)."""
    cols = ["Symbol", "Signal date", "Bought", "Buy price"]
    return tr[tr["Bought"] <= day][cols].sort_values(["Bought", "Symbol"]).reset_index(drop=True)


def test_dive_zone_backtest_is_blind_to_later_prices():
    ohlc, spy = _panel()
    vix = pd.Series(np.where(np.arange(len(spy)) % 90 < 20, 28.0, 15.0), index=spy.index)
    a = leader_dip.backtest(ohlc, spy, vix=vix, cost_bps=10)
    assert len(a["trades"]) > 20, "the synthetic panel should trade"
    for i in range(300, 690, 15):
        day = ohlc["Close"].index[i]
        fut, spy2 = _scramble_after(ohlc, spy, day, seed=i)
        b = leader_dip.backtest(fut, spy2, vix=vix, cost_bps=10)
        pd.testing.assert_series_equal(a["equity"].loc[:day], b["equity"].loc[:day])
        pd.testing.assert_frame_equal(_bought_by(a["trades"], day), _bought_by(b["trades"], day))


def test_breakout_rider_backtest_is_blind_to_later_prices():
    ohlc, qqq = _panel(seed=5)
    a = breakout_rider.backtest(ohlc, qqq, cost_bps=10)
    assert len(a["trades"]) > 10
    for i in range(300, 690, 15):
        day = ohlc["Close"].index[i]
        fut, qqq2 = _scramble_after(ohlc, qqq, day, seed=i)
        b = breakout_rider.backtest(fut, qqq2, cost_bps=10)
        pd.testing.assert_series_equal(a["equity"].loc[:day], b["equity"].loc[:day])
        pd.testing.assert_frame_equal(_bought_by(a["trades"], day), _bought_by(b["trades"], day))


def _row(frames: dict, keys, i):
    return {k: frames[k].iloc[i] for k in keys}


@pytest.mark.parametrize("strategy", ["dive_zone", "breakout"])
def test_every_signal_is_the_same_with_the_future_cut_off(strategy):
    """Signals, targets, limits and exits for each day, computed with all data vs with data ending that day."""
    ohlc, _ = _panel(seed=21)
    vix = pd.Series(np.where(np.arange(len(ohlc["Close"])) % 70 < 15, 27.0, 14.0), index=ohlc["Close"].index)
    if strategy == "dive_zone":
        fn, keys = (lambda p, v: leader_dip.plus_frames(p, vix=v)), ("buy", "exit", "limit", "target", "gain")
    else:
        fn, keys = (lambda p, v: breakout_rider.signal_frames(p)), ("buy", "exit", "limit", "score")
    full = fn(ohlc, vix)
    for i in range(260, len(vix)):
        cut = fn({f: x.iloc[: i + 1] for f, x in ohlc.items()}, vix.iloc[: i + 1])
        for k in keys:
            pd.testing.assert_series_equal(full[k].iloc[i], cut[k].iloc[-1], check_names=False, obj=f"{k} on row {i}")


def test_earnings_miss_check_is_blind_to_later_reports():
    ohlc, spy = _panel(seed=8)
    idx = ohlc["Close"].index
    day = idx[500]
    early = pd.DataFrame({"sym": ["S20", "S25", "S29"], "day": [idx[300], idx[420], idx[480]]})
    late = pd.concat([early, pd.DataFrame({"sym": ["S20", "S29"], "day": [idx[520], idx[600]]})], ignore_index=True)
    a = leader_dip.backtest(ohlc, spy, misses=early)
    b = leader_dip.backtest(ohlc, spy, misses=late)
    pd.testing.assert_series_equal(a["equity"].loc[:day], b["equity"].loc[:day])


def test_dive_zone_live_reading_matches_the_backtest_signal():
    """The Playbook's "today" scan (``latest``) and the backtest (``plus_frames``) must agree on the last close,
    otherwise the app would show signals the tested system never took (or hide ones it did)."""
    ohlc, _ = _panel(seed=11)
    vix = pd.Series(22.0, index=ohlc["Close"].index)
    agree = 0
    for end in range(450, 700, 5):
        sub = {f: x.iloc[:end] for f, x in ohlc.items()}
        frames = leader_dip.plus_frames(sub, vix=vix.iloc[:end])
        bt = frames["buy"].iloc[-1]
        ref = leader_dip.six_month_gain(sub["Close"]).iloc[-1]
        now = leader_dip.latest(sub["Close"], reference_gains=ref, ohlc=sub, vix=vix.iloc[:end])
        live = now["Signal"].reindex(bt.index).fillna(False).astype(bool)
        mism = bt.index[bt.to_numpy() != live.to_numpy()].tolist()
        assert not mism, f"day {end}: live and backtest disagree on {mism}"
        agree += int(bt.sum())
    assert agree > 5, "the check should cover days with real signals"


def test_breakout_live_reading_matches_the_backtest_signal():
    ohlc, qqq = _panel(seed=13)
    hits = 0
    for end in range(450, 700, 5):
        sub = {f: x.iloc[:end] for f, x in ohlc.items()}
        bt = breakout_rider.signal_frames(sub)["buy"].iloc[-1]
        live = breakout_rider.latest(sub, qqq.iloc[:end])["Signal"].reindex(bt.index).fillna(False).astype(bool)
        assert (bt.to_numpy() == live.to_numpy()).all(), f"day {end}"
        hits += int(bt.sum())
    assert hits > 3


def test_missed_recently_covers_the_same_sessions_as_the_backtest():
    """The live check (``missed_recently``, weekdays) and the backtest mask (``recent_miss``, sessions) must switch a
    stock off for the same days (no holidays in a weekday calendar)."""
    idx = pd.bdate_range("2025-01-01", periods=80)
    ed = pd.DataFrame({"Reported EPS": [1.0], "EPS Estimate": [1.2], "Surprise(%)": [-16.0]},
                      index=pd.DatetimeIndex([idx[10] + pd.Timedelta(hours=16, minutes=5)]))  # after the close
    rd = leader_dip.report_days(ed).assign(sym="X")
    mask = leader_dip.recent_miss(idx, pd.Index(["X"]), rd)["X"]
    live = pd.Series([leader_dip.missed_recently(ed, d) for d in idx], index=idx)
    pd.testing.assert_series_equal(mask, live, check_names=False)
    assert not live.iloc[10] and live.iloc[11]  # an after-close miss reacts the next session


def test_speculation_stage_history_uses_only_past_prices():
    rng = np.random.default_rng(4)
    idx = pd.bdate_range("2021-01-01", periods=700)
    c = pd.Series(50 * np.exp(np.cumsum(rng.normal(0.001, 0.03, 700))), index=idx)
    spy = pd.Series(400 * np.exp(np.cumsum(rng.normal(0.0004, 0.01, 700))), index=idx)
    day = idx[500]
    a = speculation.stage_history(c, spy)
    c2, spy2 = c.copy(), spy.copy()
    c2.loc[c2.index > day] *= 0.2
    spy2.loc[spy2.index > day] *= 3.0
    b = speculation.stage_history(c2, spy2)
    pd.testing.assert_series_equal(a.loc[:day], b.loc[:day])


def test_theme_basket_keeps_a_foreign_listing_return_across_holidays():
    """A Tokyo stock is missing on New York-only days (and vice versa). Its return over a holiday gap must still
    count toward the theme basket, not vanish."""
    us = pd.bdate_range("2025-01-01", periods=300)
    jp = us.delete([50, 120, 200])           # Tokyo holidays
    extra = pd.DatetimeIndex(["2025-03-08"])  # a Saturday-session-style day only Tokyo trades (forces a union row)
    jp_c = pd.Series(np.linspace(100, 200, len(jp) + 1), index=jp.append(extra).sort_values())  # +100% straight up
    us_c = pd.Series(100.0, index=us)                                                             # flat
    close = pd.DataFrame({"5803.T": jp_c, "GFUZ": us_c})
    _, themes = speculation.radar(close)
    fusion = themes.set_index("key").loc["fusion"]
    # basket = half a stock that doubled, half a flat one, with daily rebalancing: well above +40% over the window
    assert fusion["12m"] > 0.25, fusion["12m"]


def test_engine_cash_returns_split_at_the_open():
    """With (overnight, intraday) cash returns, money spent at the open only earns the overnight part that day,
    and money freed at the open earns that day's intraday part."""
    idx = pd.bdate_range("2024-01-01", periods=6)
    flat = pd.DataFrame({"X": 100.0}, index=idx)
    ohlc = {"Open": flat, "High": flat, "Low": flat, "Close": flat}
    buy = pd.DataFrame({"X": [True, False, False, False, False, False]}, index=idx)
    on = np.array([0, 0.0, 0, 0, 0, 0])
    intra = np.array([0, 0.10, 0, 0, 0, 0])  # the market rises 10% from the open to the close on day 1
    one = swing_engine.run(ohlc, buy, buy.astype(float), np.ones(6, bool), (on, intra), max_days=2, slots=1,
                           cost_bps=0)
    # all money went into X at day 1's open, so the cash sleeve's intraday 10% must not be earned
    assert one["equity"].iloc[1] == pytest.approx(1.0)
    old = swing_engine.run(ohlc, buy, buy.astype(float), np.ones(6, bool), on + intra, max_days=2, slots=1,
                           cost_bps=0)
    assert old["equity"].iloc[1] == pytest.approx(1.1)  # the close-to-close shortcut counts it twice


def test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day():
    """Cash policy: SPY is sold before the open to cover the day's limit buys. If the limit never fills, that money
    waits in cash for the day (it goes back into SPY at the close), so it misses SPY's open-to-close move."""
    idx = pd.bdate_range("2024-01-01", periods=4)
    flat = pd.DataFrame({"X": 100.0}, index=idx)
    ohlc = {"Open": flat, "High": flat, "Low": flat, "Close": flat}
    buy = pd.DataFrame({"X": [True, False, False, False]}, index=idx)
    limit = pd.DataFrame({"X": 90.0}, index=idx)  # never reached
    on, intra = np.zeros(4), np.array([0, 0.10, 0, 0])
    one = swing_engine.run(ohlc, buy, buy.astype(float), np.ones(4, bool), (on, intra), limit=limit, max_days=5,
                           slots=2, cost_bps=0)
    # half the account was set aside for the one order (2 slots): only the other half earns the 10%
    assert one["equity"].iloc[1] == pytest.approx(1.05)
    assert one["trades"].empty


def test_vault_fills_missing_stocks_and_leaves_full_downloads_alone():
    from sharkfin import vault

    idx = pd.bdate_range("2020-01-01", periods=300)
    mk = lambda v: pd.DataFrame(v, index=idx)
    v = {f: mk({"GONE": np.linspace(10, 20, 300), "KEPT": np.full(300, 7.0)}) for f in vault.FIELDS}
    dl = {f: mk({"AAA": np.linspace(50, 60, 300), "KEPT": np.full(300, 5.0)}) for f in vault.FIELDS}
    dl["Close"].loc[idx[:-1], "GONE"] = np.nan  # Yahoo kept only the last quote
    out = vault.fill(dl, vault=v)
    assert out["Close"]["GONE"].notna().all() and out["Close"]["GONE"].iloc[0] == 10  # taken from the vault
    assert (out["Close"]["KEPT"] == 5.0).all()  # a full download wins
    assert set(out) == set(dl) and (out["Close"]["AAA"] == dl["Close"]["AAA"]).all()


def test_broken_price_feeds_are_dropped_but_real_crashes_are_kept():
    from sharkfin import vault

    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2007-01-01", periods=500)
    real = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, 500)))
    crash = real.copy()
    crash[300:] *= 0.3       # one real 70% collapse (a 2008-style failure)
    crash[302:] *= 1.6       # and a big rebound
    junk = real.copy()
    junk[::17] *= 1.8        # a feed that spikes and snaps back over and over
    close = pd.DataFrame({"REAL": real, "CRASH": crash, "JUNK": junk}, index=idx)
    assert vault.broken_columns(close) == ["JUNK"]
