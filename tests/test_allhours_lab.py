"""No-peeking checks for the all-hours lab's price lookups and session labels."""

import numpy as np
import pandas as pd

from sharkfin import allhours_lab as L

NY = "America/New_York"


def _bars(start="2025-03-03 16:00", n=24, step="5min"):
    t = pd.date_range(start, periods=n, freq=step, tz=NY)
    c = np.arange(n, dtype=float) + 100
    return pd.DataFrame({"o": c - 0.5, "c": c, "v": 1.0, "vw": c}, index=t)


def test_price_at_uses_only_bars_that_ended():
    g = _bars()
    ts = pd.Timestamp("2025-03-03 16:30", tz=NY)
    # The bar starting 16:25 ends at 16:30, so it counts; the bar starting 16:30 must not.
    assert L._price_at(g, ts) == g.loc[pd.Timestamp("2025-03-03 16:25", tz=NY), "c"]
    assert L._price_at(g, ts - pd.Timedelta(seconds=1)) == g.loc[pd.Timestamp("2025-03-03 16:20", tz=NY), "c"]


def test_entry_is_at_or_after_signal_time():
    g = _bars()
    ts = pd.Timestamp("2025-03-03 17:00", tz=NY)
    px, t = L._first_open_at_or_after(g, ts, ts + pd.Timedelta(hours=3))
    assert t >= ts and px == g.loc[t, "o"]


def test_changing_later_prices_does_not_change_the_signal():
    g = _bars()
    ts = pd.Timestamp("2025-03-03 16:45", tz=NY)
    before = L._price_at(g, ts)
    g2 = g.copy()
    g2.loc[g2.index >= ts, ["o", "c"]] *= 10
    assert L._price_at(g2, ts) == before


def test_btc_at_uses_closed_hourly_bars():
    idx = pd.date_range("2025-03-03 00:00", periods=48, freq="h", tz=NY)
    p = pd.Series(np.arange(48, dtype=float), index=idx)
    # Bar starting 15:00 closes at 16:00: that is the last price known at 16:00.
    assert L.btc_at(p, pd.Timestamp("2025-03-03 16:00", tz=NY)) == p[pd.Timestamp("2025-03-03 15:00", tz=NY)]


def test_segments_cover_every_hour_once():
    idx = pd.date_range("2025-03-02 00:00", periods=24 * 14, freq="h", tz=NY)
    seg = L.segment(idx)
    assert seg.notna().all()
    assert set(seg.unique()) == {"weekend", "US day 9-16", "US pre/after 4-9, 16-20", "US night 20-4"}
    assert seg[pd.Timestamp("2025-03-04 11:00", tz=NY)] == "US day 9-16"
    assert seg[pd.Timestamp("2025-03-08 11:00", tz=NY)] == "weekend"
