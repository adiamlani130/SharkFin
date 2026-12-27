"""Tech swing lab: the engine fills at the next open, and no rule's past decisions change when later data is cut."""

import numpy as np
import pandas as pd

from research import tech_swing_lab as L
from sharkfin import walkforward


def _fake(days=900, n=12, seed=3):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2010-01-01", periods=days)
    names = [f"S{i}" for i in range(n)]
    r = rng.normal(0.0005, 0.02, (days, n))
    r[:, 1] = r[:, 0] + rng.normal(0, 0.001, days)  # S1 is a second share class of S0
    close = pd.DataFrame(100 * np.exp(np.cumsum(r, axis=0)), index=dates, columns=names)
    open_ = close.shift(1) * (1 + rng.normal(0, 0.003, (days, n)))
    open_.iloc[0] = close.iloc[0]
    high = np.maximum(open_, close) * 1.01
    low = np.minimum(open_, close) * 0.99
    vol = pd.DataFrame(rng.uniform(1e6, 2e6, (days, n)) * np.arange(1, n + 1), index=dates, columns=names)
    tech = pd.DataFrame(True, index=dates, columns=names)
    etf = pd.DataFrame({"QQQ": close.mean(axis=1), "SPY": close.mean(axis=1) * 0.9}, index=dates)
    return {"panel": {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": vol},
            "members": tech, "tech": tech, "dates": dates, "rf": pd.Series(0.0001, index=dates),
            "etf_close": etf, "etf_open": etf}


def test_simulate_buys_at_next_open_and_charges_costs():
    d = _fake(days=30, n=2)
    C, O = d["panel"]["Close"], d["panel"]["Open"]
    t = C.index[5]
    w = pd.DataFrame({"S0": [1.0], "S1": [0.0]}, index=[t])
    res = L.simulate(w, O, C, pd.Series(0.0, index=C.index), cost_bps=10, start=C.index[1])
    r = res["returns"]
    assert r.loc[:t].abs().max() == 0  # nothing owned on or before the decision day
    day = C.index[6]
    assert np.isclose(r.loc[day], (1 - 0.001) * C.loc[day, "S0"] / O.loc[day, "S0"] - 1)
    nxt = C.index[7]
    assert np.isclose(r.loc[nxt], C.loc[nxt, "S0"] / C.loc[day, "S0"] - 1)


def test_drop_twins_keeps_one_share_class():
    d = _fake()
    C = d["panel"]["Close"]
    at = L.month_ends(d["dates"])[-3:]
    sc = pd.DataFrame(1.0, index=at, columns=C.columns)
    sc["S0"], sc["S1"] = 5.0, 4.0
    out = L.drop_twins(sc, C)
    assert out["S1"].isna().all() and out["S0"].notna().all()
    assert out.drop(columns=["S1"]).notna().all().all()


def _cut(d, end):
    out = walkforward.cut({k: v for k, v in d.items() if k != "dates"}, end)
    out["dates"] = d["dates"][d["dates"] <= end]
    return out


def test_generals_and_troops_past_decisions_ignore_later_data():
    d = _fake()
    gate = L.breadth(d) >= 0.5
    full = L.tech_giants(d, n=3, gate=gate, start=d["dates"][300])["weights"]
    end = d["dates"][700]
    dc = _cut(d, end)
    part = L.tech_giants(dc, n=3, gate=L.breadth(dc) >= 0.5, start=d["dates"][300])["weights"]
    common = part.index.intersection(full.index)
    assert len(common) > 10
    pd.testing.assert_frame_equal(part.loc[common], full.loc[common])


def test_stock_and_switch_signals_ignore_later_data():
    d = _fake()
    end = d["dates"][650]
    dc = _cut(d, end)
    for kind in ("momentum", "high52", "smooth"):
        a = L.stock_rule(d, kind, 6, n=3, keep=5, start=d["dates"][300])["weights"]
        b = L.stock_rule(dc, kind, 6, n=3, keep=5, start=d["dates"][300])["weights"]
        common = b.index.intersection(a.index)
        pd.testing.assert_frame_equal(b.loc[common], a.loc[common])
    full_b, part_b = L.breadth(d), L.breadth(dc)
    pd.testing.assert_series_equal(part_b, full_b.loc[part_b.index])
