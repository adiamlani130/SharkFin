"""Moonshot lab engines: weights act only from the next session, and rules never see later prices."""

import numpy as np
import pandas as pd

from research import moonshot_lab as m
from sharkfin import playbook as pb


def fake(n=400, names=("AAA", "BBB", "QQQ", "SPY"), seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2022-01-03", periods=n)
    c = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, (n, len(names))), axis=0)), index=dates,
                     columns=list(names))
    return {"close": c, "open": c.shift(1).bfill(), "high": c * 1.01, "low": c * 0.99, "dates": dates,
            "rf": pd.Series(0.0, index=dates), "tbill": pd.Series(0.0, index=dates)}


def test_basket_weights_start_next_session():
    d = fake()
    t = d["dates"][100]
    w = pd.DataFrame({"AAA": [1.0], "BBB": [0.0]}, index=[t])
    r = m.basket(d, w, cost=0.0)
    ra = d["close"]["AAA"].pct_change()
    assert r.loc[:t].abs().sum() == 0.0          # nothing held on or before the decision day
    assert np.isclose(r.iloc[101], ra.iloc[101])  # held from the next session


def test_momentum_ignores_future_prices():
    d = fake()
    base = m.momentum(d, ["AAA", "BBB"], top=1, look=63)
    d2 = fake()
    cut = d2["dates"][300]
    d2["close"].loc[cut:, "BBB"] *= 5             # a later jump in BBB
    alt = m.momentum(d2, ["AAA", "BBB"], top=1, look=63)
    pd.testing.assert_series_equal(base.loc[: d["dates"][299]], alt.loc[: d["dates"][299]])


def test_etf_switch_uses_previous_close():
    d = fake()
    pos = pd.Series(0.0, index=d["dates"])
    pos.iloc[200:] = 1.0
    r = m.etf(d, "QQQ", pos)
    assert np.isclose(r.iloc[200], 0.0)          # decided at day 200's close, so not in on day 200
    assert not np.isclose(r.iloc[201], 0.0)


def test_best_year_counts_a_running_year():
    idx = pd.bdate_range("2021-10-01", "2026-06-30")
    r = pd.Series(0.0, index=idx)
    r.loc["2026-01-05"] = 0.5
    r.loc["2023-03-01"] = 0.2
    b = pb.best_year(r)
    assert b["year"] == 2026 and np.isclose(b["return"], 0.5) and b["partial"]
