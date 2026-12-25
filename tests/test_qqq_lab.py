"""QQQ lab: no look-ahead in the position rules and the leveraged-fund engine, on made-up prices."""
import numpy as np
import pandas as pd

from research import qqq_lab as q


def _fake(n=900, seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2015-01-02", periods=n)
    c = pd.Series(100 * np.exp(np.cumsum(rng.normal(0.0004, 0.012, n))), index=idx)
    o = c.shift(1).fillna(100) * np.exp(rng.normal(0, 0.004, n))
    px = pd.DataFrame({"o": o, "h": np.maximum(o, c) * 1.004, "l": np.minimum(o, c) * 0.996, "c": c})
    vix = pd.Series(15 + 25 * rng.random(n), index=idx)
    rf = pd.Series(0.0001, index=idx)
    return {"qqq_px": px, "vix": vix, "vxn": vix + 3, "rf": rf}


def _cut(d, k):
    return {key: (v.iloc[:k] if hasattr(v, "iloc") else v) for key, v in d.items()}


def test_positions_use_only_the_past():
    d = _fake()
    for fn in (q.qqq_200, q.jump_gate, q.fear_pos):
        full, part = fn(d), fn(_cut(d, 700))
        pd.testing.assert_series_equal(full.iloc[:700], part, check_names=False)


def test_etf_and_call_returns_use_only_the_past():
    d = _fake()
    pos = q.qqq_200(d)
    full = q.etf_returns(d["qqq_px"], pos, d["rf"], 3.0, q.LEV_FEE)
    part = q.etf_returns(d["qqq_px"].iloc[:700], pos.iloc[:700], d["rf"].iloc[:700], 3.0, q.LEV_FEE)
    pd.testing.assert_series_equal(full.iloc[:700], part)
    pd.testing.assert_series_equal(q.call_overlay(d).iloc[:700], q.call_overlay(_cut(d, 700)))


def test_etf_engine_matches_buy_and_hold_and_fills_next_open():
    d = _fake()
    px, rf = d["qqq_px"], d["rf"]
    held = q.etf_returns(px, pd.Series(1.0, index=px.index), rf, cost=0.0)
    cc = px["c"].pct_change()
    assert np.allclose(held.iloc[2:], cc.iloc[2:])
    # a position decided at close t earns nothing on day t itself
    pos = pd.Series(0.0, index=px.index)
    pos.iloc[100:] = 1.0
    r = q.etf_returns(px, pos, rf, cost=0.0)
    assert np.isclose(r.iloc[100], rf.iloc[100])
    assert np.isclose(r.iloc[101], px["c"].iloc[101] / px["o"].iloc[101] - 1)
