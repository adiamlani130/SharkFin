"""Offline checks for the Merton / Black-Scholes usefulness lab (no downloads)."""
import numpy as np
import pandas as pd

from research import jump_lab as jl
from research import merton_bs_check as mb


def test_model_free_share_is_a_share():
    rng = np.random.default_rng(0)
    close = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.01, 800))),
                      index=pd.bdate_range("2020-01-01", periods=800))
    s = mb.model_free_share(close).dropna()
    assert len(s) and ((s > 0.05) & (s < 1)).all()        # top 5% of days carry more than 5% of variance


def test_gate_pays_cost_on_switches_and_cash_when_out():
    idx = pd.bdate_range("2024-01-01", periods=4)
    ret = pd.Series([0.01, 0.01, 0.01, 0.01], index=idx)
    rf = pd.Series(0.0001, index=idx)
    gate = pd.Series([1, 1, 0, 1.0], index=idx)
    g = mb.gated(ret, gate, rf)
    assert g.iloc[1] == 0.01
    assert abs(g.iloc[2] - (0.0001 - mb.COST)) < 1e-12
    assert abs(g.iloc[3] - (0.01 - mb.COST)) < 1e-12


def test_merton_fattens_far_put_but_not_long_atm_call():
    sigma, lam, mu_j, delta = 0.12, 1.0, -0.08, 0.06
    tot = np.sqrt(sigma ** 2 + lam * (mu_j ** 2 + delta ** 2))
    far_put_m = float(jl.merton_price(100, 85, 30 / 365, 0.04, sigma, lam, mu_j, delta, call=False))
    far_put_b = float(jl.bs_price(100, 85, 30 / 365, 0.04, tot, call=False))
    atm_m = float(jl.merton_price(100, 100, 240 / 365, 0.04, sigma, lam, mu_j, delta, call=True))
    atm_b = float(jl.bs_price(100, 100, 240 / 365, 0.04, tot, call=True))
    assert far_put_m > 1.5 * far_put_b
    assert abs(atm_m / atm_b - 1) < 0.05


def test_app_shock_profile_and_mood_are_sane():
    from sharkfin import jumps
    rng = np.random.default_rng(1)
    r = rng.normal(0, 0.012, 700)
    r[rng.integers(0, 700, 12)] -= 0.07                      # a dozen shock days
    close = pd.Series(100 * np.exp(np.cumsum(r)), index=pd.bdate_range("2023-01-02", periods=700))
    sp = jumps.shock_profile(close)
    assert sp and sp["drop5_merton"] > sp["drop5_bell"]       # jumps make -5% days more common than a bell curve
    m = jumps.market_mood(close, {"day": 0.10, "week": 0.15, "month": 0.40})
    assert m["month"]["label"][0] in ("Nervous", "Fearful") and np.isfinite(m["day"]["move"])
    assert jumps.mood_label(float("nan"))[0] == "—"


def test_call_view_breakeven_and_scenarios():
    from sharkfin import options
    p = options.bs_price(100, 100, 0.66, 0.40)
    v = options.call_view(100, 100, 0.66, p)
    assert abs(v["iv"] - 0.40) < 1e-4
    assert v["up20"] > 0 > v["flat"] > v["down10"]
    assert abs(v["breakeven"] - (100 + p)) < 1e-9
