"""Implied-vol surface and Breeden-Litzenberger odds (sharkfin.implied)."""
import math

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

from sharkfin import implied


def chain(F, T, iv_fn, strikes, r=0.04):
    """Discounted call and put mids for an expiry, priced off a known smile."""
    rows = []
    for K in strikes:
        v = iv_fn(K)
        for cp in (1, -1):
            rows.append(dict(strike=K, cp=cp, mid=float(implied.black(F, K, T, v, cp)) * math.exp(-r * T)))
    return pd.DataFrame(rows)


def test_black_and_implied_vol_round_trip():
    K = np.array([80, 100, 120.0])
    px = implied.black(100, K, 0.5, 0.3, 1)
    assert np.allclose(implied.implied_vol(px, 100, K, 0.5, 1), 0.3, atol=1e-6)
    put = implied.black(100, K, 0.5, 0.3, -1)
    assert np.allclose(px - put, 100 - K)  # put-call parity on a forward
    assert np.isnan(implied.implied_vol(0.0, 100, 120, 0.5, 1))  # below intrinsic / no value
    assert np.isnan(implied.implied_vol(150.0, 100, 120, 0.5, 1))  # above the forward: impossible


def test_flat_vol_gives_lognormal_odds():
    F, T, v = 100.0, 0.25, 0.25
    q = chain(F, T, lambda K: v, np.arange(60, 150, 2.5))
    sm = implied.fit_expiry(q, spot=F * math.exp(-0.04 * T), T=T, r=0.04)
    assert sm is not None and abs(sm.F - F) < 0.05
    assert sm.rmse < 0.002 and abs(sm.atm_iv() - v) < 0.003
    d = implied.distribution(sm)
    for K in (80, 90, 110, 120):
        d2 = (math.log(F / K) - 0.5 * v * v * T) / (v * math.sqrt(T))
        assert d.prob_below(K) == pytest.approx(norm.cdf(-d2), abs=0.006)
    assert np.all(np.diff(d.cdf) >= 0) and d.cdf[0] == 0 and d.cdf[-1] == pytest.approx(1)
    mean = np.sum(d.K * np.gradient(d.cdf))
    assert mean == pytest.approx(F, rel=0.01)  # martingale: the forward is the mean


def test_skewed_smile_fattens_the_left_tail():
    F, T = 100.0, 0.25
    p = (0.004, 0.08, -0.7, 0.02, 0.1)  # an equity-like SVI smile
    q = chain(F, T, lambda K: float(implied.svi_iv(math.log(K / F), p, T)), np.arange(55, 150, 2.5))
    sm = implied.fit_expiry(q, spot=F, T=T)
    assert sm is not None and sm.rmse < 0.005
    assert float(sm.iv(85)) > float(sm.iv(100)) > float(sm.iv(115)) - 0.02  # puts dearer than calls
    d = implied.distribution(sm)
    flat = implied.distribution(implied.Smile(sm.expiry, T, F, (sm.atm_iv() ** 2 * T, 0, 0, 0, 1e-3), -1, 1, 0, 0))
    assert d.prob_below(80) > flat.prob_below(80)  # skew = more crash odds than a bell curve with the same ATM vol


def test_surface_odds_grid_and_headline():
    spot, today = 100.0, pd.Timestamp("2026-12-28")
    frames = []
    for days in (30, 91, 182):
        T = days / 365
        q = chain(spot, T, lambda K, T=T: 0.3 + 0.1 * max(0, math.log(spot / K)), np.arange(50, 160, 2.5), r=0.0)
        frames.append(q.assign(expiry=(today + pd.Timedelta(days=days)).strftime("%Y-%m-%d")))
    s = implied.build("TEST", spot, pd.concat(frames), today, r=0.0, source="test")
    assert [sm.days for sm in s.smiles] == [30, 91, 182]
    o = s.odds()
    assert (o["p-20"].diff().dropna() > 0).all()  # more time, more chance of a 20% drop
    assert ((o["lo68"] < spot) & (o["hi68"] > spot)).all()
    g = s.regular_grid(np.linspace(0.7, 1.3, 13), [10, 30, 60, 91, 120, 182, 400])
    assert g.shape == (7, 13) and g.notna().all().all()
    assert g.loc[30, 1.0] == pytest.approx(s.smiles[0].iv(spot), abs=1e-6)  # on an expiry: that expiry's smile
    assert g.loc[10, 0.9] == pytest.approx(g.loc[30, 0.9])  # flat before the first expiry
    lo, hi = sorted((g.loc[30, 1.0], g.loc[91, 1.0]))
    assert lo - 1e-9 <= g.loc[60, 1.0] <= hi + 1e-9
    assert s.skew(30) > 0
    text = implied.headline(o.iloc[0].to_dict(), spot, "TEST")
    assert "down 20% or more" in text and "%" in text


def test_pick_expiries_and_clean_quotes():
    today = pd.Timestamp("2026-12-28")
    exps = [(today + pd.Timedelta(days=d)).strftime("%Y-%m-%d") for d in (1, 4, 8, 15, 32, 60, 95, 200, 380, 800)]
    picked = implied.pick_expiries(exps, today)
    assert exps[0] not in picked and exps[1] not in picked and exps[-1] not in picked  # too short / too long
    assert picked == sorted(picked) and len(picked) == len(set(picked))
    q = pd.DataFrame(dict(bid=[1.0, 0, 1.0, 0.01], ask=[1.2, 0.5, 3.0, 0.03], strike=[1, 2, 3, 4], cp=1, expiry="x"))
    c = implied.clean_quotes(q)
    assert list(c["strike"]) == [1]  # no bid, too wide, and too cheap are dropped
    assert c["mid"].iloc[0] == pytest.approx(1.1)


def test_fear_map_files_are_consistent():
    from sharkfin import implied_ui

    fd = implied_ui.fear_data()
    if fd is None:
        pytest.skip("fear map not built")
    g, d, c = fd
    assert set(g["symbol"]) == {"SPY", "QQQ"} and set(d["symbol"]) == {"SPY", "QQQ"}
    for sym in ("SPY", "QQQ"):
        x = d[d["symbol"] == sym]
        assert len(x) > 400 and x["atm30"].between(0.04, 1.5).all()
        assert x["skew"].median() > 0  # puts over calls, almost always
        frame = g[(g["symbol"] == sym) & (g["date"] == g["date"].max())]
        assert len(frame) == len(set(frame["days"])) * len(set(frame["moneyness"]))
    assert ((c["pit"] >= 0) & (c["pit"] <= 1)).all()
