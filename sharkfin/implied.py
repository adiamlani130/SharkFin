"""What option prices imply: an implied-volatility surface and the market's probability odds for a stock's price.

How it works, in four steps:

1. **Quotes.** Pull the option chain (Yahoo; Alpaca's free quote feed as a fallback). Keep the out-of-the-money
   side at each strike (puts below the forward price, calls above), which are the liquid ones, and price each at
   the bid/ask midpoint.
2. **Implied volatility.** Run Black's formula backwards to get the volatility each price implies. The forward
   price comes from put-call parity, so dividends and borrow costs need no separate input.
3. **Smile fit.** Per expiry, fit Gatheral's SVI curve to total implied variance ``w(k) = iv^2 * T`` across
   log-moneyness ``k = ln(K / F)``. SVI is the standard desk parametrisation: smooth, five numbers, and its wings
   grow linearly, which keeps tail odds sane where no strikes trade.
4. **Breeden-Litzenberger.** The chance that the price ends below K is ``1 + dC/dK`` (C: undiscounted call price
   from the fitted smile), and the curvature ``d2C/dK2`` is the probability density. So the smile *is* a
   probability distribution for the price at expiry.

These are **risk-neutral** odds: what option prices imply once the market's appetite for insurance is in them. They
are not a forecast. Downside odds usually run higher than how often drops really happen, because buyers pay up
for crash protection (see ``docs/IMPLIED_ODDS.md`` for how SPY and QQQ odds compared with outcomes since 2024).
"""
from __future__ import annotations

import logging
import math
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.special import ndtr

log = logging.getLogger("sharkfin.implied")

TARGET_DAYS = (7, 14, 30, 45, 60, 90, 120, 180, 270, 365, 540)  # expiries fetched for the surface (nearest to each)
MIN_DAYS, MAX_DAYS = 5, 760


# ----------------------------------------------------------------------------------------------- Black's formula
def black(F, K, T, sigma, cp):
    """Undiscounted European price on a forward (Black-76). cp: +1 call, -1 put. Vectorised."""
    F, K, T, sigma, cp = (np.asarray(a, dtype=float) for a in (F, K, T, sigma, cp))
    with np.errstate(divide="ignore", invalid="ignore"):
        st = sigma * np.sqrt(np.maximum(T, 0.0))
        d1 = (np.log(F / K) + 0.5 * st * st) / st
        px = cp * (F * ndtr(cp * d1) - K * ndtr(cp * (d1 - st)))
    return np.where(st > 0, px, np.maximum(cp * (F - K), 0.0))


def implied_vol(price, F, K, T, cp, lo: float = 1e-3, hi: float = 5.0, iters: int = 64):
    """Volatility that makes ``black`` equal an undiscounted price. Bisection, vectorised; NaN where the price is
    outside the no-arbitrage bounds (below intrinsic value or above the forward/strike)."""
    price, F, K, T, cp = np.broadcast_arrays(*(np.asarray(a, dtype=float) for a in (price, F, K, T, cp)))
    intrinsic = np.maximum(cp * (F - K), 0.0)
    cap = np.where(cp > 0, F, K)
    bad = ~np.isfinite(price) | (price <= intrinsic + 1e-9) | (price >= cap) | (T <= 0)
    a, b = np.full(price.shape, lo), np.full(price.shape, hi)
    for _ in range(iters):
        m = 0.5 * (a + b)
        low = black(F, K, T, m, cp) < price
        a, b = np.where(low, m, a), np.where(low, b, m)
    out = 0.5 * (a + b)
    return np.where(bad | (out > hi * 0.999) | (out < lo * 1.001), np.nan, out)


# ----------------------------------------------------------------------------------------------------- SVI smile
def svi_w(k, p):
    """Raw SVI total variance: a + b * (rho * (k - m) + sqrt((k - m)^2 + s^2))."""
    a, b, rho, m, s = p
    k = np.asarray(k, dtype=float)
    return a + b * (rho * (k - m) + np.sqrt((k - m) ** 2 + s * s))


def fit_svi(k, iv, T, weights=None) -> tuple | None:
    """Least-squares SVI fit to implied vols at log-moneyness k for one expiry. Returns (a, b, rho, m, s) or None.

    Fitted on implied vol (not variance) so the wings don't dominate, from a few starting points; the parameters are
    kept in the region where total variance stays positive. Butterfly arbitrage is not imposed here; the density
    step clips any small negative patch and renormalises."""
    k, iv = np.asarray(k, dtype=float), np.asarray(iv, dtype=float)
    ok = np.isfinite(k) & np.isfinite(iv) & (iv > 0)
    if ok.sum() < 5:
        return None
    k, iv = k[ok], iv[ok]
    w8 = np.ones_like(k) if weights is None else np.sqrt(np.clip(np.asarray(weights, dtype=float)[ok], 1e-6, None))
    w_mkt = iv * iv * T
    atm = float(np.interp(0.0, np.sort(k), w_mkt[np.argsort(k)]))
    span = max(float(k.max() - k.min()), 0.05)

    def resid(p):
        w = svi_w(k, p)
        return (np.sqrt(np.maximum(w, 1e-10) / T) - iv) * w8

    lo = [-atm, 0.0, -0.999, k.min() - span, 1e-3]
    hi = [atm * 2 + 1e-4, 5.0, 0.999, k.max() + span, 2.0]
    best = None
    for rho0 in (-0.7, -0.3, 0.0):
        for s0 in (0.05, 0.2):
            b0 = max(atm / max(span, 0.1), 0.01)
            p0 = np.clip([atm * 0.5, b0, rho0, 0.0, s0], np.array(lo) + 1e-9, np.array(hi) - 1e-9)
            try:
                r = least_squares(resid, p0, bounds=(lo, hi), method="trf", max_nfev=400)
            except Exception:  # pragma: no cover - degenerate input
                continue
            if best is None or r.cost < best.cost:
                best = r
    if best is None:
        return None
    a, b, rho, m, s = best.x
    if a + b * s * math.sqrt(max(1 - rho * rho, 0.0)) <= 0:  # minimum total variance must be positive
        return None
    return tuple(float(x) for x in best.x)


def svi_iv(k, p, T):
    return np.sqrt(np.maximum(svi_w(k, p), 1e-10) / T)


# --------------------------------------------------------------------------------------------------- one expiry
@dataclass
class Smile:
    expiry: pd.Timestamp
    T: float                 # years
    F: float                 # forward price, from put-call parity
    params: tuple            # SVI (a, b, rho, m, s)
    k_lo: float              # lowest and highest fitted log-moneyness (where quotes really are)
    k_hi: float
    n: int                   # quotes used
    rmse: float              # fit error, in vol points
    quotes: pd.DataFrame = field(repr=False, default_factory=pd.DataFrame)

    @property
    def days(self) -> int:
        return int(round(self.T * 365))

    def iv(self, K):
        return svi_iv(np.log(np.asarray(K, dtype=float) / self.F), self.params, self.T)

    def atm_iv(self) -> float:
        return float(self.iv(self.F))


def forward_from_parity(q: pd.DataFrame, spot: float, T: float, r: float) -> float:
    """Forward price from call minus put at the strikes nearest the spot: F = K + e^(rT) * (C - P)."""
    both = q.pivot_table(index="strike", columns="cp", values="mid", aggfunc="mean")
    if {1, -1} <= set(both.columns):
        both = both.dropna()
        both = both.iloc[np.argsort(np.abs(both.index.values - spot))[:6]]
        if len(both) >= 2:
            f = both.index.values + math.exp(r * T) * (both[1].values - both[-1].values)
            f = float(np.median(f))
            if 0.8 * spot < f < 1.25 * spot:
                return f
    return spot * math.exp(r * T)


def fit_expiry(q: pd.DataFrame, spot: float, T: float, r: float = 0.04, expiry=None) -> Smile | None:
    """Fit one expiry. ``q`` columns: strike, cp (+1/-1), mid, and optionally weight (bigger = more trusted)."""
    q = q[(q["mid"] > 0) & np.isfinite(q["mid"])].copy()
    if len(q) < 6 or T <= 0:
        return None
    F = forward_from_parity(q, spot, T, r)
    otm = q[((q["cp"] < 0) & (q["strike"] < F)) | ((q["cp"] > 0) & (q["strike"] >= F))].copy()
    otm = otm[(otm["strike"] > F * 0.3) & (otm["strike"] < F * 3)]
    if len(otm) < 5:
        return None
    otm["iv"] = implied_vol(otm["mid"].values * math.exp(r * T), F, otm["strike"].values, T, otm["cp"].values)
    otm = otm.dropna(subset=["iv"])
    otm = otm[(otm["iv"] > 0.02) & (otm["iv"] < 4)]
    if len(otm) < 5:
        return None
    otm["k"] = np.log(otm["strike"] / F)
    p = fit_svi(otm["k"].values, otm["iv"].values, T, otm["weight"].values if "weight" in otm else None)
    if p is None:
        return None
    err = svi_iv(otm["k"].values, p, T) - otm["iv"].values
    return Smile(pd.Timestamp(expiry) if expiry is not None else pd.NaT, T, F, p, float(otm["k"].min()),
                 float(otm["k"].max()), len(otm), float(np.sqrt(np.mean(err * err))), otm)


# ---------------------------------------------------------------------------------------- Breeden-Litzenberger
@dataclass
class Distribution:
    K: np.ndarray            # price grid
    cdf: np.ndarray          # chance the price at expiry ends at or below K
    pdf: np.ndarray          # probability density per dollar
    F: float
    T: float

    def prob_below(self, x: float) -> float:
        return float(np.interp(x, self.K, self.cdf, left=0.0, right=1.0))

    def prob_above(self, x: float) -> float:
        return 1.0 - self.prob_below(x)

    def quantile(self, p: float) -> float:
        return float(np.interp(p, self.cdf, self.K))

    def mean_abs_move(self, spot: float) -> float:
        """Expected size of the move from today's price, as a share of it."""
        w = np.gradient(self.cdf)
        return float(np.sum(np.abs(self.K / spot - 1) * w) / max(w.sum(), 1e-12))


def distribution(sm: Smile, n: int = 1201, width: float = 6.0) -> Distribution:
    """Breeden-Litzenberger on the fitted smile: CDF(K) = 1 + dC/dK, density = d2C/dK2 (undiscounted calls).

    The grid spans ``width`` standard deviations of log price either side of the forward. Small negative-density
    patches (from a smile that isn't perfectly arbitrage-free) are clipped by forcing the CDF to rise."""
    sd = max(sm.atm_iv() * math.sqrt(sm.T), 0.02)
    k = np.linspace(-width * sd * 1.3, width * sd, n)  # a longer left side: equity smiles have fat left tails
    K = sm.F * np.exp(k)
    C = black(sm.F, K, sm.T, sm.iv(K), 1)
    cdf = 1.0 + np.gradient(C, K)
    cdf = np.clip(cdf, 0.0, 1.0)
    cdf = np.maximum.accumulate(cdf)  # monotone
    cdf = (cdf - cdf[0]) / max(cdf[-1] - cdf[0], 1e-12)  # all mass on the grid
    pdf = np.gradient(cdf, K)
    return Distribution(K, cdf, np.maximum(pdf, 0.0), sm.F, sm.T)


def odds_row(sm: Smile, spot: float, moves=(-0.2, -0.1, 0.1, 0.2)) -> dict:
    """The market-implied odds for one expiry, relative to today's price."""
    d = distribution(sm)
    row = {"expiry": sm.expiry, "days": sm.days, "atm_iv": sm.atm_iv(), "move": d.mean_abs_move(spot),
           "lo68": d.quantile(0.16), "median": d.quantile(0.5), "hi68": d.quantile(0.84),
           "lo95": d.quantile(0.025), "hi95": d.quantile(0.975)}
    for m in moves:
        lvl = spot * (1 + m)
        row[f"p{int(round(m * 100)):+d}"] = d.prob_below(lvl) if m < 0 else d.prob_above(lvl)
    row["p_up"] = d.prob_above(spot)
    return row


# ---------------------------------------------------------------------------------------------- whole surface
@dataclass
class Surface:
    symbol: str
    spot: float
    asof: pd.Timestamp
    source: str
    smiles: list[Smile]

    def odds(self, moves=(-0.2, -0.1, 0.1, 0.2)) -> pd.DataFrame:
        return pd.DataFrame([odds_row(s, self.spot, moves) for s in self.smiles])

    def regular_grid(self, moneyness, days) -> pd.DataFrame:
        """Implied vol on a fixed grid of moneyness (strike / today's price) x days to expiry. Between expiries,
        total variance is interpolated linearly in time (the standard way: it keeps calendar spreads positive);
        before the first expiry and after the last, the nearest smile's vol is held flat."""
        m = np.asarray(moneyness, dtype=float)
        T = np.array([s.T for s in self.smiles])
        W = np.array([s.iv(self.spot * m) ** 2 * s.T for s in self.smiles])  # expiries x moneyness
        out = np.empty((len(days), len(m)))
        for i, d in enumerate(days):
            t = d / 365
            if t <= T[0]:
                out[i] = np.sqrt(W[0] / T[0])
            elif t >= T[-1]:
                out[i] = np.sqrt(W[-1] / T[-1])
            else:
                j = int(np.searchsorted(T, t))
                a = (t - T[j - 1]) / (T[j] - T[j - 1])
                out[i] = np.sqrt(np.maximum((1 - a) * W[j - 1] + a * W[j], 1e-10) / t)
        return pd.DataFrame(out, index=list(days), columns=np.round(m, 4))

    def skew(self, days: int = 30) -> float:
        """Vol of a strike 10% below the price minus 10% above, at the expiry nearest ``days``. Positive = crash
        insurance costs more than upside bets (normal for stocks)."""
        if not self.smiles:
            return np.nan
        s = min(self.smiles, key=lambda x: abs(x.days - days))
        return float(s.iv(self.spot * 0.9) - s.iv(self.spot * 1.1))


def pick_expiries(expiries, today: pd.Timestamp, targets=TARGET_DAYS) -> list[str]:
    """The listed expiry nearest each target number of days (unique, in order)."""
    exps = sorted({pd.Timestamp(e) for e in expiries})
    exps = [e for e in exps if MIN_DAYS <= (e - today).days <= MAX_DAYS]
    if not exps:
        return []
    days = np.array([(e - today).days for e in exps])
    chosen = []
    for t in targets:
        if t > days.max() * 1.25:
            break
        e = exps[int(np.argmin(np.abs(days - t)))]
        if e not in chosen:
            chosen.append(e)
    return [e.strftime("%Y-%m-%d") for e in chosen]


def build(symbol: str, spot: float, quotes: pd.DataFrame, asof=None, r: float = 0.04, source: str = "") -> Surface:
    """Fit every expiry in ``quotes`` (columns expiry, strike, cp, mid[, weight]). Expiries that don't fit cleanly
    (too few quotes, or a fit more than 8 vol points off on average) are dropped."""
    asof = pd.Timestamp(asof or pd.Timestamp.now(tz="America/New_York").tz_localize(None)).normalize()
    smiles = []
    for exp, q in quotes.groupby("expiry"):
        # Expiry at 4 pm New York; time in calendar years.
        T = max(((pd.Timestamp(exp) + pd.Timedelta(hours=16)) - (asof + pd.Timedelta(hours=16))).total_seconds(), 0)
        T /= 365 * 86400
        if T * 365 < MIN_DAYS - 0.5:
            continue
        sm = fit_expiry(q, spot, T, r, exp)
        if sm is not None and sm.rmse < 0.08:
            smiles.append(sm)
    smiles.sort(key=lambda s: s.T)
    return Surface(symbol, spot, asof, source, smiles)


# --------------------------------------------------------------------------------------------- live option chain
def _yahoo_quotes(symbol: str, today: pd.Timestamp) -> pd.DataFrame:
    from sharkfin import data

    t = data._yf().Ticker(symbol)
    exps = pick_expiries(t.options or (), today)
    rows = []
    for e in exps:
        try:
            ch = t.option_chain(e)
        except Exception as ex:  # pragma: no cover - network
            log.warning("option_chain(%s, %s) failed: %s", symbol, e, ex)
            continue
        for df, cp in ((ch.calls, 1), (ch.puts, -1)):
            if df is None or df.empty:
                continue
            d = pd.DataFrame({"strike": df["strike"].astype(float), "bid": df["bid"].astype(float),
                              "ask": df["ask"].astype(float), "volume": df.get("volume"), "oi": df.get("openInterest")})
            d["expiry"], d["cp"] = e, cp
            rows.append(d)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def _alpaca_quotes(symbol: str, spot: float, today: pd.Timestamp) -> pd.DataFrame:
    """Alpaca's free (indicative) option quotes: a fallback when Yahoo's chain is unavailable."""
    import requests

    from sharkfin import data

    keys = data.alpaca_keys()
    if not keys or not spot > 0:
        return pd.DataFrame()
    params = {"feed": "indicative", "limit": 1000,
              "expiration_date_gte": (today + pd.Timedelta(days=MIN_DAYS)).strftime("%Y-%m-%d"),
              "expiration_date_lte": (today + pd.Timedelta(days=MAX_DAYS)).strftime("%Y-%m-%d"),
              "strike_price_gte": f"{spot * 0.4:.2f}", "strike_price_lte": f"{spot * 1.8:.2f}"}
    rows, token = [], None
    for _ in range(40):
        if token:
            params["page_token"] = token
        try:
            r = requests.get(f"https://data.alpaca.markets/v1beta1/options/snapshots/{symbol}", params=params,
                             timeout=(5, 30), headers={"APCA-API-KEY-ID": keys[0], "APCA-API-SECRET-KEY": keys[1]})
            if r.status_code >= 400:
                break
            j = r.json()
        except Exception as ex:  # pragma: no cover - network
            log.warning("Alpaca option snapshots %s failed: %s", symbol, ex)
            break
        for occ, snap in (j.get("snapshots") or {}).items():
            q = snap.get("latestQuote") or {}
            tail = occ[len(occ) - 15:]  # YYMMDD + C/P + 8-digit strike
            rows.append({"expiry": pd.Timestamp("20" + tail[:6]).strftime("%Y-%m-%d"), "cp": 1 if tail[6] == "C" else -1,
                         "strike": int(tail[7:]) / 1000, "bid": q.get("bp", np.nan), "ask": q.get("ap", np.nan)})
        token = j.get("next_page_token")
        if not token:
            break
    q = pd.DataFrame(rows)
    if q.empty:
        return q
    keep = set(pick_expiries(q["expiry"].unique(), today))
    return q[q["expiry"].isin(keep)].reset_index(drop=True)


def clean_quotes(q: pd.DataFrame) -> pd.DataFrame:
    """Two-sided quotes with a sane spread, priced at the midpoint; weight = 1 / relative spread."""
    if q.empty:
        return q
    q = q.copy()
    for c in ("bid", "ask"):
        q[c] = pd.to_numeric(q[c], errors="coerce")
    q = q[(q["bid"] > 0) & (q["ask"] > q["bid"])]
    q["mid"] = (q["bid"] + q["ask"]) / 2
    rel = (q["ask"] - q["bid"]) / q["mid"]
    q = q[(q["mid"] >= 0.05) & (rel <= 0.6)]
    q["weight"] = 1 / np.maximum(rel[q.index], 0.02)
    return q.reset_index(drop=True)


def live_surface(symbol: str, spot: float, r: float = 0.04) -> Surface | None:
    """Today's surface for ``symbol`` from Yahoo's chain, or Alpaca's quotes when Yahoo has none."""
    today = pd.Timestamp.now(tz="America/New_York").tz_localize(None).normalize()
    for name, get in (("Yahoo", lambda: _yahoo_quotes(symbol, today)),
                      ("Alpaca", lambda: _alpaca_quotes(symbol, spot, today))):
        try:
            q = clean_quotes(get())
        except Exception as ex:  # pragma: no cover - network
            log.warning("%s option quotes for %s failed: %s", name, symbol, ex)
            continue
        if len(q) < 20:
            continue
        s = build(symbol, spot, q, today, r, name)
        if len(s.smiles) >= 2:
            return s
    return None


def headline(row: dict, spot: float, symbol: str) -> str:
    """One plain-English sentence for an odds row."""
    when = pd.Timestamp(row["expiry"]).strftime("%b %-d, %Y")
    return (f"Options imply a **{row['p-20']:.0%}** chance {symbol} is down 20% or more by {when}, and a "
            f"**{row['p+20']:.0%}** chance it is up 20% or more. The middle two-thirds of outcomes run from "
            f"${row['lo68']:,.0f} to ${row['hi68']:,.0f} (today ${spot:,.0f}).")
