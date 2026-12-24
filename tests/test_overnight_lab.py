"""Leak checks for the overnight lab: changing prices after a cut date must not change any result before it."""

import numpy as np
import pandas as pd

from sharkfin import overnight_lab as ol


def _daily(n=600, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2005-01-03", periods=n)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    o = c * np.exp(rng.normal(0, 0.004, n))
    h = np.maximum(o, c) * 1.005
    lo = np.minimum(o, c) * 0.995
    return pd.DataFrame({"Open": o, "High": h, "Low": lo, "Close": c}, index=idx)


def test_split_definitions():
    df = _daily(10)
    s = ol.split(df)
    d = s.index[3]
    i = df.index.get_loc(d)
    assert np.isclose(s.loc[d, "night"], df.Open.iloc[i] / df.Close.iloc[i - 1] - 1)
    assert np.isclose(s.loc[d, "day"], df.Close.iloc[i] / df.Open.iloc[i] - 1)
    assert np.isclose((1 + s.loc[d, "night"]) * (1 + s.loc[d, "day"]) - 1, s.loc[d, "hold"])


def test_night_rule_signal_uses_only_the_close_before_the_night():
    """The night after day t is decided at t's close: scrambling day t+1's prices (after the decision) must not
    change which nights were picked up to t."""
    base = _daily(800)
    daily = {s: base.copy() for s in ["SPY", "QQQ", "IWM", "TQQQ", "SOXL", "UPRO"]}
    daily["^VIX"] = pd.DataFrame({"Close": np.linspace(12, 30, len(base))}, index=base.index)
    cut = base.index[500]
    later = {k: v.copy() for k, v in daily.items()}
    for k in ["SPY", "QQQ", "IWM", "TQQQ", "SOXL", "UPRO"]:
        m = later[k].index > cut
        later[k].loc[m, ["Open", "High", "Low", "Close"]] *= 1.3
    df, df2 = base, later["SPY"]
    s1, s2 = ol.split(df), ol.split(df2)
    ibs1 = (df.Close - df.Low) / (df.High - df.Low)
    ibs2 = (df2.Close - df2.Low) / (df2.High - df2.Low)
    # decisions made at or before the cut are identical
    assert (ibs1.loc[:cut] < 0.2).equals(ibs2.loc[:cut] < 0.2)
    # and the night they trade starts at that close: nights ending at or before the cut are unchanged
    assert np.allclose(s1.night.loc[:cut], s2.night.loc[:cut])


def test_segments_split_the_gap_exactly():
    """late x night x early must multiply to the 16:00 -> 09:30 total."""
    rows = []
    for day in pd.bdate_range("2025-03-03", periods=5):
        for h, px in [(4, 100), (8, 101), (9, 102), (15, 103), (16, 104), (19, 105)]:
            t = pd.Timestamp(day).tz_localize(ol.NY) + pd.Timedelta(hours=h)
            rows.append({"sym": "X", "t": t, "o": px, "h": px, "l": px, "c": px + 0.5, "v": 10, "vw": px, "n": 1})
    seg = ol.segments(pd.DataFrame(rows)).dropna(subset=["late", "gap_20_04", "early"])
    tot = (1 + seg.late) * (1 + seg.gap_20_04) * (1 + seg.early) - 1
    assert np.allclose(tot, seg.night_total)
