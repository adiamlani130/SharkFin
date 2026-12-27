"""Offline checks for the GEX reading beside the VIX (sharkfin.gex)."""
import numpy as np
import pandas as pd

from sharkfin import gex


def _fake(n=900, seed=0):
    """GEX that sets the size of the next day's move: low GEX -> 2% daily swings, high -> 0.5%."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2020-01-01", periods=n)
    g = rng.normal(0, 1, n)
    vol = np.where(g < np.quantile(g, 0.3), 0.02, 0.005)
    r = np.r_[0, rng.normal(0, 1, n - 1) * vol[:-1]]          # day i's GEX sets day i+1's move
    price = 100 * np.exp(np.cumsum(r))
    vix = pd.Series(16 + rng.normal(0, 1, n), index=idx)
    return pd.DataFrame({"price": price, "gex": g * 1e9}, index=idx), vix


def test_trailing_pct_only_looks_back():
    x = pd.Series(np.arange(300, dtype=float))
    p = gex.trailing_pct(x, 252)
    assert p.iloc[:252].isna().all() and (p.iloc[252:] == 1.0).all()
    y = x.copy()
    y.iloc[-1] = -5                                           # changing the last value changes nothing before it
    assert gex.trailing_pct(y, 252).iloc[:-1].equals(p.iloc[:-1])


def test_low_gex_means_bigger_next_moves():
    g, vix = _fake()
    s = gex.stats(gex.table(g, vix))
    assert s["by_gex"]["low"]["avg_move"] > 2 * s["by_gex"]["high"]["avg_move"]
    assert s["by_gex"]["low"]["ratio"] > s["by_gex"]["high"]["ratio"]


def test_outlook_labels_and_handles_missing_inputs():
    g, vix = _fake()
    g.iloc[-1, g.columns.get_loc("gex")] = g["gex"].min() - 1          # lowest of the year, and negative
    o = gex.outlook(g, vix, today=g.index[-1])
    assert o["band"] == "low" and o["regime"] == "Amplified" and o["tone"] == "neg"
    assert np.isfinite(o["expected_move"]) and o["expected_move"] > o["implied_day"] * 0.3
    assert not o["stale"]
    assert gex.outlook(g, None, today=g.index[-1] + pd.Timedelta(days=20))["stale"]
    assert np.isnan(gex.outlook(g, None)["expected_move"])
    assert gex.outlook(pd.DataFrame(), vix) is None
    assert len(gex.band_table(o["stats"])) == 3
