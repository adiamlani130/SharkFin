"""Fat-tail risk with Merton's jump-diffusion: a stock's "shock profile" and the market's mood.

Merton (1976) adds a stream of sudden jumps to the bell-curve (Black-Scholes) model of returns. That makes bad days
and crashes as common as they really are, which the bell curve gets wrong. Research behind every number here is in
docs/MERTON_BS_CHECK.md ("Part 2"):

* Shock profile: over 50 large stocks, 2006-2026, Merton's forecast of next year's -5% days missed by 3.4 days on
  average, vs 3.6 for counting the last two years and 4.2 for a bell curve.
* Market mood: options-implied volatility (VIX family) against Merton's "fair" volatility from two years of history.
  It describes the mood well, but tested as a buy/sell signal or as a filter on Dive Zone / Breakout Rider it added
  nothing beyond VIX, so the app shows it as context only.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import optimize, stats

WINDOW = 504                     # two years of daily returns
# Options-implied vol / Merton fair vol of the S&P: each index's own quartiles and 90th percentile (calm below the
# first, nervous above the second, fearful above the third). VIX 1990-2026, VIX9D 2011-2026, VIX1D Apr 2023-Dec 2026.
MOOD_CUTS = {"month": (0.93, 1.38, 1.67), "week": (0.79, 1.21, 1.61), "day": (0.63, 1.02, 1.38)}


def fit(returns, dt: float = 1 / 252) -> dict | None:
    """Maximum-likelihood Merton fit to daily log returns (same bounds as research/jump_lab.py)."""
    r = np.asarray(returns, float)
    r = r[np.isfinite(r)]
    if len(r) < 250:
        return None
    sd = r.std() / math.sqrt(dt)
    n = np.arange(9)[None, :]

    def nll(p):
        mu, sigma, lam, mu_j, delta = p
        k = math.exp(mu_j + 0.5 * delta ** 2) - 1
        m = (mu - 0.5 * sigma ** 2 - lam * k) * dt + n * mu_j
        v = sigma ** 2 * dt + n * delta ** 2
        comp = stats.poisson.logpmf(n, lam * dt) - 0.5 * np.log(2 * np.pi * v) - (r[:, None] - m) ** 2 / (2 * v)
        mx = comp.max(axis=1, keepdims=True)
        return -(mx[:, 0] + np.log(np.exp(comp - mx).sum(axis=1))).sum()
    try:
        res = optimize.minimize(nll, [r.mean() / dt, 0.8 * sd, 3.0, -0.02, 0.03], method="L-BFGS-B",
                                bounds=[(-1.0, 1.0), (0.02, 1.5), (0.0, 20.0), (-0.25, 0.15), (0.02, 0.30)])
    except (ValueError, FloatingPointError):
        return None
    mu, sigma, lam, mu_j, delta = res.x
    return dict(mu=mu, sigma=sigma, lam=lam, mu_j=mu_j, delta=delta)


def cdf(x: float, p: dict, t: float, n_max: int = 60) -> float:
    """P(log return over t years < x), zero drift."""
    k = math.exp(p["mu_j"] + 0.5 * p["delta"] ** 2) - 1
    n = np.arange(n_max + 1)
    w = stats.poisson.pmf(n, p["lam"] * t)
    m = (-0.5 * p["sigma"] ** 2 - p["lam"] * k) * t + n * p["mu_j"]
    v = p["sigma"] ** 2 * t + n * p["delta"] ** 2
    return float((w * stats.norm.cdf((x - m) / np.sqrt(v))).sum())


def bell_cdf(x: float, vol: float, t: float) -> float:
    return float(stats.norm.cdf((x + 0.5 * vol ** 2 * t) / (vol * math.sqrt(t))))


def fair_vol(p: dict) -> float:
    """Total yearly volatility the fit implies: the steady wiggle plus the jumps."""
    return math.sqrt(p["sigma"] ** 2 + p["lam"] * (p["mu_j"] ** 2 + p["delta"] ** 2))


def shock_profile(close: pd.Series) -> dict | None:
    """How often this stock has really bad days and months, from its last two years, three ways."""
    lr = np.log(close.dropna()).diff().dropna().iloc[-WINDOW:]
    p = fit(lr.to_numpy())
    if p is None:
        return None
    vol = float(lr.std() * math.sqrt(252))
    d5, d10, m10 = math.log(0.95), math.log(0.90), math.log(0.90)
    years = len(lr) / 252
    return dict(
        drop5_merton=252 * cdf(d5, p, 1 / 252), drop5_bell=252 * bell_cdf(d5, vol, 1 / 252),
        drop5_seen=float((lr < d5).sum() / years),
        drop10_merton=252 * cdf(d10, p, 1 / 252), drop10_bell=252 * bell_cdf(d10, vol, 1 / 252),
        drop10_seen=float((lr < d10).sum() / years),
        month10_merton=cdf(m10, p, 21 / 252), month10_bell=bell_cdf(m10, vol, 21 / 252),
        jump_share=p["lam"] * (p["mu_j"] ** 2 + p["delta"] ** 2) / fair_vol(p) ** 2, vol=vol, years=years, fit=p)


def mood_label(ratio: float, horizon: str = "month") -> tuple[str, str]:
    """(label, tone) for options-implied vol / Merton fair vol at a horizon ('day', 'week' or 'month')."""
    if not np.isfinite(ratio):
        return "—", "neu"
    a, b, c = MOOD_CUTS[horizon]
    if ratio < a:
        return "Calm", "pos"
    if ratio < b:
        return "Normal", "neu"
    if ratio < c:
        return "Nervous", "neg"
    return "Fearful", "neg"


def market_mood(spx: pd.Series, implied: dict) -> dict | None:
    """Day, week and month mood. ``implied`` maps 'day' / 'week' / 'month' to an options-implied yearly vol (decimal),
    e.g. VIX1D, VIX9D and VIX. Each horizon gets the options' typical move (one standard deviation), Merton's odds of a
    big drop from history, and the mood label from options vs history."""
    lr = np.log(spx.dropna()).diff().dropna().iloc[-WINDOW:]
    p = fit(lr.to_numpy())
    if p is None:
        return None
    fv = fair_vol(p)
    out = {"fair_vol": fv}
    for h, days, drop in (("day", 1, -0.02), ("week", 5, -0.04), ("month", 21, -0.08)):
        iv = implied.get(h, np.nan)
        t = days / 252
        ratio = iv / fv if np.isfinite(iv) and fv > 0 else np.nan
        out[h] = dict(move=iv * math.sqrt(t) if np.isfinite(iv) else np.nan, implied_vol=iv, ratio=ratio,
                      label=mood_label(ratio, h), drop=drop,
                      odds_history=cdf(math.log(1 + drop), p, t))
    return out
