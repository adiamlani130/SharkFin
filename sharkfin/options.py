"""Black-Scholes for the app: price, implied volatility, and the long-dated call view on Breakout Rider signals.

Research behind the call view (docs/MERTON_BS_CHECK.md): 73 real Breakout Rider trades from Feb 2024 on, replayed
with ~8-month at-the-money calls at real prices, averaged +55% a trade vs +12% for the same trades in shares. The
median call trade lost 15% and 42% won, so the average comes from a few big winners.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import optimize, stats


def bs_price(S: float, K: float, T: float, vol: float, call: bool = True, r: float = 0.04) -> float:
    if T <= 0 or vol <= 0:
        return max(0.0, (S - K) if call else (K - S))
    sq = vol * math.sqrt(T)
    d1 = (math.log(S / K) + (r + 0.5 * vol ** 2) * T) / sq
    d2 = d1 - sq
    if call:
        return S * stats.norm.cdf(d1) - K * math.exp(-r * T) * stats.norm.cdf(d2)
    return K * math.exp(-r * T) * stats.norm.cdf(-d2) - S * stats.norm.cdf(-d1)


def implied_vol(price: float, S: float, K: float, T: float, call: bool = True, r: float = 0.04) -> float:
    intrinsic = max(0.0, (S - K * math.exp(-r * T)) if call else (K * math.exp(-r * T) - S))
    if not np.isfinite(price) or price <= intrinsic + 1e-6 or T <= 0:
        return np.nan
    try:
        return optimize.brentq(lambda v: bs_price(S, K, T, v, call, r) - price, 1e-3, 5.0, xtol=1e-6)
    except ValueError:
        return np.nan


def call_view(S: float, K: float, T: float, price: float, r: float = 0.04) -> dict:
    """What a long call does: breakeven at expiry, implied vol, and its value after 3 months if the stock is up 20%,
    flat, or down 10% (same implied vol, Black-Scholes)."""
    iv = implied_vol(price, S, K, T, True, r)
    out = dict(iv=iv, breakeven=K + price, breakeven_move=(K + price) / S - 1, cost=100 * price)
    t2 = max(T - 0.25, 1 / 365)
    for lab, mv in (("up20", 0.20), ("flat", 0.0), ("down10", -0.10)):
        out[lab] = bs_price(S * (1 + mv), K, t2, iv, True, r) / price - 1 if np.isfinite(iv) else np.nan
    return out
