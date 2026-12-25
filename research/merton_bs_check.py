"""Does Merton (jump-diffusion) or Black-Scholes help with anything real in SharkFin? Research only.

Four tests, each written so the answer could come out "no":

1. ``gate``: the jump-share gate from the Nov 2026 neuro lab ("hold only when SPY's Merton jump share is above
   its 1-year average"), frozen exactly as it was, graded on data it never saw: the S&P 500 from 1960 to 2005,
   15 other stock ETFs, and the forward window since it was frozen (Nov 16 2026). A model-free "jump share"
   (share of variance from the biggest 5% of days) is run beside it, to see whether Merton adds anything.
2. ``volfc``: is Merton's fair volatility a better forecast of next-month S&P volatility than plain inputs
   (VIX and recent realised vol)? Walk-forward regressions, graded out of sample.
3. ``shortvol``: selling one-month S&P straddles (Black-Scholes priced off VIX), timed by the volatility risk
   premium measured the Black-Scholes way (VIX minus realised vol) or the Merton way (VIX minus Merton fair vol).
4. ``realputs`` / ``breakout``: real SPY put prices (Alpaca, Feb 2024 on) against Black-Scholes and Merton
   fair values, and Breakout Rider trades replayed with real long-dated call prices.

Data cache: ``.lab6/`` (gitignored). Run: ``python -m research.merton_bs_check all``.
"""
from __future__ import annotations

import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / ".lab6"
OUT = LAB / "out"
FROZEN = pd.Timestamp("2026-11-16")
FOUND_FROM, FOUND_TO = pd.Timestamp("2021-10-13"), pd.Timestamp("2026-11-15")
COST = 0.0003                      # 3 bp a switch, as in the frozen scoreboard
FRESH_ETFS = ["IWM", "DIA", "MDY", "EFA", "EEM", "EWJ", "XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB"]


def px() -> dict:
    return pickle.load(open(LAB / "ohlcv.pkl", "rb"))


def tbill_daily(idx: pd.DatetimeIndex) -> pd.Series:
    irx = px()["Close"]["^IRX"].reindex(idx).ffill().fillna(0)
    return irx / 100 / 252


def sharpe(r: pd.Series) -> float:
    r = r.dropna()
    return float(r.mean() / r.std() * math.sqrt(252)) if len(r) > 20 and r.std() > 0 else np.nan


def maxdd(r: pd.Series) -> float:
    eq = (1 + r.dropna()).cumprod()
    return float((eq / eq.cummax() - 1).min()) if len(eq) else np.nan


def jump_share(fits: pd.DataFrame) -> pd.Series:
    jv = fits["lam"] * (fits["mu_j"] ** 2 + fits["delta"] ** 2)
    return jv / (fits["sigma"] ** 2 + jv)


def zscore(x: pd.Series, n=252, min_n=120) -> pd.Series:
    return (x - x.rolling(n, min_periods=min_n).mean()) / x.rolling(n, min_periods=min_n).std()


def model_free_share(close: pd.Series, window=504, top=0.05) -> pd.Series:
    """Share of trailing two-year variance that came from the biggest 5% of days (no model at all)."""
    r2 = np.log(close).diff() ** 2

    def f(a):
        a = np.sort(a)
        k = max(1, int(round(len(a) * top)))
        return a[-k:].sum() / a.sum() if a.sum() > 0 else np.nan
    return r2.rolling(window, min_periods=window).apply(f, raw=True)


# ------------------------------------------------------------------------------------------------ 1. gate


def approx_dividend(idx: pd.DatetimeIndex) -> pd.Series:
    """^GSPC is a price index. Add an approximate S&P dividend yield by era (rounded decade averages), so holding
    stocks is not unfairly penalised against T-bills. Approximation, good to about half a point a year."""
    y = pd.Series(0.0, index=idx)
    for a, b, dy in (("1958", "1969", 0.032), ("1970", "1979", 0.042), ("1980", "1989", 0.042),
                     ("1990", "1999", 0.024), ("2000", "2009", 0.018), ("2010", "2026", 0.019)):
        y[(idx >= a) & (idx <= f"{b}-12-31")] = dy / 252
    return y


def placebo(n=300, seed=7) -> dict:
    """S&P 1960-2005: shift the Merton gate in time by a random 1-40 years (wrapping around) and re-grade.
    If many shifted gates do as well as the real one, the real one's gain is not special."""
    g = pd.read_pickle(LAB / "gspc_long.pkl")
    z = zscore(jump_share(pd.read_pickle(LAB / "fits_gspc.pkl")))
    ret = g.pct_change().shift(-1) + approx_dividend(g.index)
    rf = tbill_daily(g.index)
    m = (ret.index >= "1960-01-01") & (ret.index <= "2005-12-31")
    gate = (z > 0).astype(float).where(z.notna()).fillna(1)
    real = sharpe(gated(ret, gate, rf)[m] - rf[m])
    rng = np.random.default_rng(seed)
    gm = gate[m].to_numpy()
    sims = []
    for _ in range(n):
        k = int(rng.integers(252, len(gm) - 252))
        gs = pd.Series(np.roll(gm, k), index=ret.index[m])
        sims.append(sharpe(gated(ret[m], gs, rf[m]) - rf[m]))
    sims = np.array(sims)
    return dict(real=real, plain=sharpe(ret[m] - rf[m]), placebo_median=float(np.median(sims)),
                placebo_95=float(np.percentile(sims, 95)), share_beating_real=float((sims >= real).mean()))


def gated(ret: pd.Series, gate: pd.Series, rf: pd.Series) -> pd.Series:
    """Gate set at close t earns close t -> t+1 (ret is already the next day's return); cash earns T-bills."""
    g = gate.reindex(ret.index).fillna(0)
    return g * ret + (1 - g) * rf - COST * g.diff().abs().fillna(0)


def gate_study() -> pd.DataFrame:
    P = px()
    C = P["Close"]
    rows = []
    # (a) S&P 500 1960-2005 on fits from ^GSPC alone (the gate was never looked at before 2006)
    g = pd.read_pickle(LAB / "gspc_long.pkl")
    fg = pd.read_pickle(LAB / "fits_gspc.pkl")
    z_m = zscore(jump_share(fg))
    z_f = zscore(model_free_share(g))
    z_t = (g / g.rolling(200).mean() - 1)          # classic trend filter, as a plain benchmark gate
    ret = g.pct_change().shift(-1) + approx_dividend(g.index)
    rf = tbill_daily(g.index)
    windows = [("1960-1979", "1960-01-01", "1979-12-31"), ("1980-1994", "1980-01-01", "1994-12-31"),
               ("1995-2005", "1995-01-01", "2005-12-31"), ("1960-2005 all", "1960-01-01", "2005-12-31")]
    for label, a, b in windows:
        m = (ret.index >= a) & (ret.index <= b)
        for sig, z in (("Merton jump share", z_m), ("model-free share", z_f), ("S&P above 200-day", z_t)):
            gate = (z > 0).astype(float).where(z.notna()).fillna(1)   # before a signal exists, just hold
            plain, gr = ret[m] - rf[m], gated(ret, gate, rf)[m] - rf[m]
            rows.append(dict(asset="S&P 500 index", window=label, signal=sig, plain_sharpe=sharpe(plain),
                             gated_sharpe=sharpe(gr), plain_dd=maxdd(ret[m]), gated_dd=maxdd(gated(ret, gate, rf)[m]),
                             in_market=float(gate[m].mean())))
    # (b) ETFs 2006-2026 on the frozen SPY fits (saved weekly fits + top-ups, exactly as the scoreboard ran)
    from research import frontier as fr
    spy = C["SPY"].dropna()
    fits = fr.topped_up_fits(spy)
    z_m = zscore(jump_share(fits))
    z_f = zscore(model_free_share(spy))
    z_t = spy / spy.rolling(200).mean() - 1
    gr_ret = pd.read_csv(ROOT / "sharkfin" / "research_data" / "growth_returns.csv", parse_dates=["Date"]).set_index("Date")
    assets = {a: C[a].dropna().pct_change().shift(-1) for a in ["SPY", "QQQ"] + FRESH_ETFS}
    # app strategies: their daily return on day t is earned close t-1 -> t, so the gate set at t-1 applies
    for s in ("dive_zone", "tech_breakout_rider"):
        assets[s] = gr_ret[s].shift(-1)
    windows = [("2006 - Oct 2021 (pick)", "2006-01-01", FOUND_FROM - pd.Timedelta(days=1)),
               ("Oct 2021 - Nov 15 2026 (where it was found)", FOUND_FROM, FOUND_TO),
               ("Nov 16 - Dec 24 2026 (forward, frozen)", FROZEN, "2026-12-31")]
    for a, ret in assets.items():
        ret = ret.dropna()
        rf = tbill_daily(ret.index)
        for label, w0, w1 in windows:
            m = (ret.index >= pd.Timestamp(w0)) & (ret.index <= pd.Timestamp(w1))
            if m.sum() < 15:
                continue
            for sig, z in (("Merton jump share", z_m), ("model-free share", z_f), ("S&P above 200-day", z_t)):
                gate = (z > 0).astype(float).where(z.notna()).fillna(1)
                gfull = gated(ret, gate, rf)
                rows.append(dict(asset=a, window=label, signal=sig, plain_sharpe=sharpe(ret[m] - rf[m]),
                                 gated_sharpe=sharpe(gfull[m] - rf[m]), plain_dd=maxdd(ret[m]), gated_dd=maxdd(gfull[m]),
                                 plain_total=float((1 + ret[m]).prod() - 1), gated_total=float((1 + gfull[m]).prod() - 1),
                                 in_market=float(gate.reindex(ret.index)[m].mean())))
    df = pd.DataFrame(rows)
    df["helped"] = df.gated_sharpe > df.plain_sharpe
    return df


# ------------------------------------------------------------------------------------------- 2. vol forecast


def vol_frame() -> pd.DataFrame:
    """Daily S&P frame: next-21-day realised vol (target) and the candidate inputs, all known at the close."""
    P = px()
    g = pd.read_pickle(LAB / "gspc_long.pkl")
    fits = pd.read_pickle(LAB / "fits_gspc.pkl")
    lr = np.log(g).diff()
    d = pd.DataFrame(index=g.index)
    d["target"] = np.sqrt((lr ** 2).rolling(21).sum().shift(-21) * 252 / 21)
    d["rv1"] = lr.abs() * math.sqrt(252)
    d["rv5"] = np.sqrt((lr ** 2).rolling(5).mean() * 252)
    d["rv22"] = np.sqrt((lr ** 2).rolling(22).mean() * 252)
    d["rv504"] = np.sqrt((lr ** 2).rolling(504).mean() * 252)     # same two years Merton sees, no model
    d["vix"] = P["Close"]["^VIX"].reindex(d.index) / 100
    jv = fits["lam"] * (fits["mu_j"] ** 2 + fits["delta"] ** 2)
    d["merton_fair"] = np.sqrt(fits["sigma"] ** 2 + jv)
    d["merton_jshare"] = jump_share(fits)
    return d.dropna(subset=["rv504", "merton_fair"])


def walk_forward_r2(d: pd.DataFrame, cols: list[str], start="2000-01-01", refit_every=21) -> tuple[float, pd.Series]:
    """Expanding-window OLS on log vols (non-overlap is not needed for an honest out-of-sample R2 because the
    fit only uses targets that were fully known by the refit day, i.e. ending 21 days before it)."""
    X = pd.DataFrame({c: d[c] if c == "merton_jshare" else np.log(d[c].clip(lower=1e-4)) for c in cols})
    y = np.log(d["target"].clip(lower=1e-4))
    idx = d.index
    preds = pd.Series(np.nan, index=idx)
    starts = np.where(idx >= pd.Timestamp(start))[0]
    for i in range(starts[0], len(idx), refit_every):
        known = idx[: max(i - 21, 0)]
        tr = pd.concat([X.loc[known], y.loc[known]], axis=1).dropna()
        if len(tr) < 500:
            continue
        A = np.column_stack([np.ones(len(tr)), tr[cols].to_numpy()])
        beta = np.linalg.lstsq(A, tr.iloc[:, -1].to_numpy(), rcond=None)[0]
        seg = idx[i: i + refit_every]
        Xs = X.loc[seg, cols]
        preds.loc[seg] = beta[0] + Xs.to_numpy() @ beta[1:]
    m = preds.notna() & y.notna()
    return preds, m


def vol_study() -> pd.DataFrame:
    d = vol_frame()
    y = np.log(d["target"].clip(lower=1e-4))
    sets = {
        "2-year realised vol (no model)": ["rv504"],
        "Merton fair vol (same 2 years)": ["merton_fair"],
        "Recent realised vol (1/5/22 days)": ["rv1", "rv5", "rv22"],
        "Recent realised + Merton fair + jump share": ["rv1", "rv5", "rv22", "merton_fair", "merton_jshare"],
        "VIX alone": ["vix"],
        "VIX + recent realised": ["vix", "rv1", "rv5", "rv22"],
        "VIX + recent realised + Merton fair + jump share": ["vix", "rv1", "rv5", "rv22", "merton_fair", "merton_jshare"],
    }
    rows = []
    for name, cols in sets.items():
        for lab, a, b in (("2000-2026", "2000-01-01", "2026-12-31"), ("2000-2012", "2000-01-01", "2012-12-31"),
                          ("2013-2026", "2013-01-01", "2026-12-31")):
            preds, m = walk_forward_r2(d, cols)
            w = m & (d.index >= a) & (d.index <= b)
            if "vix" not in cols:      # VIX starts 1990; keep the same days for every model
                w = w & d["vix"].notna()
            e = y[w] - preds[w]
            base = y[w] - y[w].mean()
            rows.append(dict(inputs=name, window=lab, r2=float(1 - (e ** 2).sum() / (base ** 2).sum()),
                             mae_volpts=float((np.exp(preds[w]) - d["target"][w]).abs().mean() * 100), days=int(w.sum())))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------- 3. short vol


def shortvol_study(iv_scale=0.9) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sell a one-month ATM S&P straddle every 21 trading days, priced with Black-Scholes at 0.9 x VIX (VIX runs
    above at-the-money vol because it includes the skew), settled on the index 21 trading days later.
    Return is on the index level (premium - payoff) / S. Timing rules use only data known at entry."""
    from research.bs import bs_price
    d = vol_frame()
    g = pd.read_pickle(LAB / "gspc_long.pkl").reindex(d.index)
    d = d[d.vix.notna()]
    ent = d.index[::21]
    rows = []
    for t0 in ent:
        i = d.index.get_loc(t0)
        if i + 21 >= len(d.index):
            break
        S0, S1 = g.iloc[g.index.get_loc(t0)], g.loc[d.index[i + 21]]
        iv = iv_scale * d.vix.iloc[i]
        prem = float(bs_price(S0, S0, 21 / 252, iv, 1) + bs_price(S0, S0, 21 / 252, iv, -1))
        pnl = (prem - abs(S1 - S0) - 0.002 * prem) / S0
        rows.append(dict(entry=t0, pnl=pnl, vrp_bs=d.vix.iloc[i] - d.rv22.iloc[i],
                         vrp_merton=d.vix.iloc[i] - d.merton_fair.iloc[i], vix=d.vix.iloc[i]))
    t = pd.DataFrame(rows).set_index("entry")
    # thresholds: each signal's expanding median (known at entry), so each rule trades about half the months
    for c in ("vrp_bs", "vrp_merton", "vix"):
        med = t[c].expanding(min_periods=24).median().shift(1)
        t[f"on_{c}"] = (t[c] > med).where(med.notna())
    out = []
    for lab, a, b in (("1992-2005", "1992", "2005"), ("2006-2016", "2006", "2016"), ("2017-2026", "2017", "2026"),
                      ("1992-2026", "1992", "2026")):
        w = t.loc[a:b]
        for rule, mask in (("every month", pd.Series(True, index=w.index)),
                           ("only when VIX - realised vol is above its median (Black-Scholes VRP)", w.on_vrp_bs == True),  # noqa: E712
                           ("only when VIX - Merton fair vol is above its median (Merton VRP)", w.on_vrp_merton == True),  # noqa: E712
                           ("only when VIX is above its median", w.on_vix == True)):  # noqa: E712
            p = w.pnl.where(mask, 0.0)          # flat months earn 0 on the index notional
            traded = w.pnl[mask]
            out.append(dict(window=lab, rule=rule, months=len(w), traded=int(mask.sum()),
                            avg_per_trade=float(traded.mean()) if len(traded) else np.nan,
                            sharpe=float(p.mean() / p.std() * math.sqrt(12)) if p.std() > 0 else np.nan,
                            worst=float(traded.min()) if len(traded) else np.nan, win=float((traded > 0).mean()) if len(traded) else np.nan))
    return t, pd.DataFrame(out)


# ------------------------------------------------------------------------------------------- 4. real option prices

OPT_SPREAD = 0.015                  # per side, as in the Nov 2026 options labs (trade bars have no bid/ask)
CONTRACTS_URL = "https://paper-api.alpaca.markets/v2/options/contracts"


def raw_daily(sym: str) -> pd.Series:
    """Unadjusted daily closes from Alpaca (option strikes are in unadjusted dollars), date-indexed."""
    from research.options_data import stock_bars
    (LAB / "stk").mkdir(parents=True, exist_ok=True)
    b = stock_bars(sym, "1Day", "2023-06-01", "2026-12-24", LAB / "stk")
    c = b["c"].copy()
    c.index = pd.DatetimeIndex(c.index).tz_localize(None).normalize() if c.index.tz is not None else pd.DatetimeIndex(c.index).normalize()
    return c


def daily_option_bars(symbols: list[str], start, end) -> pd.DataFrame:
    from research.options_data import option_bars
    b = option_bars(symbols, "1Day", start, end)
    if len(b):
        b["d"] = b["t"].dt.tz_localize(None).dt.normalize()
    return b


def realputs_study() -> pd.DataFrame:
    """Sell a ~30-day SPY put (5% out of the money, and at the money) every 5 trading days from Feb 2024, priced
    at that day's real volume-weighted trade price, held to expiry. Beside each: Black-Scholes fair value (vol =
    trailing 21-day realised) and Merton fair value (jump model fitted to SPY's trailing two years), both using
    only data up to the day before entry."""
    from research import jump_lab as jl
    from research.bs import bs_price
    from research.options_data import occ
    cache = LAB / "realputs_raw.pkl"
    S = raw_daily("SPY")
    P = px()
    adj = P["Close"]["SPY"]
    lr = np.log(adj).diff()
    rv21 = np.sqrt((lr ** 2).rolling(21).mean() * 252)
    fits = pd.read_pickle(LAB / "fits_spy.pkl")
    irx = P["Close"]["^IRX"].ffill() / 100
    days = S.index[(S.index >= "2024-02-05") & (S.index <= "2026-11-20")]
    rows = pickle.load(open(cache, "rb")) if cache.exists() else {}
    for t0 in days[::5]:
        if t0 in rows:
            continue
        prev = S.index[S.index < t0][-1]
        s_prev = S[prev]
        exps = [t0 + pd.Timedelta(days=k) for k in range(26, 37)]
        exps = [e for e in exps if e.weekday() < 5]
        strikes = {"5% OTM": round(0.95 * s_prev), "ATM": round(s_prev)}
        syms = {(lab, e): occ("SPY", e, "P", k) for lab, k in strikes.items() for e in exps}
        b = daily_option_bars(list(syms.values()), t0, t0)
        got = set(b["symbol"]) if len(b) else set()
        rec = {}
        for lab, k in strikes.items():
            cands = sorted([e for e in exps if syms[(lab, e)] in got], key=lambda e: abs((e - t0).days - 30))
            if not cands:
                continue
            e = cands[0]
            if e > S.index[-1]:
                continue
            e_close = S[S.index <= e].iloc[-1]
            p0 = float(b.loc[b.symbol == syms[(lab, e)], "vw"].iloc[0])
            T = (e - t0).days / 365
            r = float(irx.asof(prev))
            f = fits.asof(prev)
            rec[lab] = dict(entry=t0, expiry=e, S=s_prev, K=k, T=T, price=p0, payoff=max(k - e_close, 0.0),
                            bs_fair=float(bs_price(s_prev, k, T, float(rv21.asof(prev)), -1, r)),
                            merton_fair=float(jl.merton_price(s_prev, k, T, r, f["sigma"], f["lam"], f["mu_j"], f["delta"], call=False)),
                            iv=jl.implied_vol(p0, s_prev, k, T, r, call=False))
        rows[t0] = rec
        pickle.dump(rows, open(cache, "wb"))
    flat = [dict(kind=lab, **v) for rec in rows.values() for lab, v in rec.items()]
    df = pd.DataFrame(flat).sort_values(["kind", "entry"])
    df["pnl_on_strike"] = (df.price - df.payoff - OPT_SPREAD * df.price) / df.K
    df["rich_bs"] = df.price / df.bs_fair
    df["rich_merton"] = df.price / df.merton_fair
    return df


def realputs_summary(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for kind, g in df.groupby("kind"):
        g = g.set_index("entry")
        base = dict(kind=kind, trades=len(g), median_market_vs_bs=float(g.rich_bs.median()),
                    median_market_vs_merton=float(g.rich_merton.median()))
        for rule, mask in (("every week", pd.Series(True, index=g.index)),
                           ("only when market / Black-Scholes fair is above its running median", None),
                           ("only when market / Merton fair is above its running median", None)):
            if mask is None:
                col = "rich_bs" if "Black" in rule else "rich_merton"
                med = g[col].expanding(min_periods=12).median().shift(1)
                mask = (g[col] > med) & med.notna()
                ref = med.notna()
            else:
                ref = pd.Series(True, index=g.index)
            x = g.pnl_on_strike[mask]
            out.append(dict(**base, rule=rule, n=int(mask.sum()), avg_pnl_on_strike=float(x.mean()),
                            win=float((x > 0).mean()), worst=float(x.min()),
                            avg_when_skipped=float(g.pnl_on_strike[ref & ~mask].mean()) if (ref & ~mask).any() else np.nan))
    return pd.DataFrame(out)


def breakout_real() -> pd.DataFrame:
    """Every Breakout Rider trade bought since Feb 2024, replayed with a real ~8-month at-the-money call: bought at
    the buy day's volume-weighted trade price, sold at the last trade on or before the sell day. Also compares the
    entry price with Black-Scholes (IV = 0.98 x trailing 60-day vol, the rule the Nov lab used) and with Merton
    fitted to that stock's own trailing two years."""
    import requests
    from research import jump_lab as jl
    from research.bs import bs_price
    from sharkfin.data import alpaca_keys
    k_, s_ = alpaca_keys()
    H = {"APCA-API-KEY-ID": k_, "APCA-API-SECRET-KEY": s_}
    t = pd.read_csv(ROOT / "sharkfin" / "research_data" / "growth_lab" / "breakout_trades.csv", parse_dates=["Bought", "Sold"])
    t = t[t.Bought >= "2024-02-01"].reset_index(drop=True)
    adj_f = LAB / "breakout_adj.pkl"
    if not adj_f.exists():
        import yfinance as yf
        tick = sorted({x.replace(".", "-") for x in t.Symbol})
        yf.download(" ".join(tick), start="2021-01-01", end="2026-12-25", auto_adjust=True, progress=False)["Close"].to_pickle(adj_f)
    adjc = pd.read_pickle(adj_f)
    cache = LAB / "breakout_real.pkl"
    done = pickle.load(open(cache, "rb")) if cache.exists() else {}
    irx = px()["Close"]["^IRX"].ffill() / 100
    for r in t.itertuples():
        key = (r.Symbol, r.Bought)
        if key in done:
            continue
        sym = r.Symbol.replace(".", "/") if "." in r.Symbol else r.Symbol
        rec = dict(sym=r.Symbol, bought=r.Bought, sold=r.Sold, shares=r.Return, open_trade=pd.isna(r.Sold))
        try:
            raw = raw_daily(sym)
        except Exception as e:  # noqa: BLE001
            done[key] = dict(rec, note=f"no stock bars: {e}")
            continue
        prev = raw.index[raw.index < r.Bought]
        if not len(prev):
            done[key] = dict(rec, note="no prior close")
            continue
        S0 = float(raw[prev[-1]])
        cons = []
        for status in ("inactive", "active"):
            params = dict(underlying_symbols=sym, status=status, type="call", limit=10000,
                          expiration_date_gte=(r.Bought + pd.Timedelta(days=170)).strftime("%Y-%m-%d"),
                          expiration_date_lte=(r.Bought + pd.Timedelta(days=300)).strftime("%Y-%m-%d"),
                          strike_price_gte=f"{S0 * 0.92:.2f}", strike_price_lte=f"{S0 * 1.08:.2f}")
            j = requests.get(CONTRACTS_URL, params=params, headers=H, timeout=60).json()
            cons += j.get("option_contracts") or []
        if not cons:
            done[key] = dict(rec, note="no contracts listed")
            continue
        c = pd.DataFrame(cons)
        c["K"] = c.strike_price.astype(float)
        c["exp"] = pd.to_datetime(c.expiration_date)
        c["score"] = (c.exp - r.Bought).dt.days.sub(240).abs() / 30 + (c.K / S0 - 1).abs() * 20
        c = c.sort_values("score").head(40)
        b = daily_option_bars(list(c.symbol), r.Bought, r.Bought + pd.Timedelta(days=4))
        if not len(b):
            done[key] = dict(rec, note="no option trades at entry")
            continue
        first = b.sort_values("d").groupby("symbol").first()
        c = c[c.symbol.isin(first.index)]
        ch = c.iloc[0]
        d0, p0 = first.loc[ch.symbol, "d"], float(first.loc[ch.symbol, "vw"])
        end = r.Sold if pd.notna(r.Sold) else pd.Timestamp("2026-12-24")
        hist = daily_option_bars([ch.symbol], d0, end)
        hist = hist[hist.d <= end].sort_values("d")
        d1, p1 = hist.d.iloc[-1], float(hist.vw.iloc[-1])
        stale = int(((raw.index > d1) & (raw.index <= end)).sum())
        # split check: raw vs adjusted move over the hold must agree
        av = adjc[r.Symbol.replace(".", "-")].dropna() if r.Symbol.replace(".", "-") in adjc else pd.Series(dtype=float)
        rawmove = raw.asof(end) / S0
        adjmove = av.asof(end) / av.asof(prev[-1]) if len(av) else np.nan
        T0 = (ch.exp - d0).days / 365
        rr = float(irx.asof(prev[-1]))
        lr = np.log(av[av.index < r.Bought]).diff().dropna() if len(av) else pd.Series(dtype=float)
        bs_fair = merton_fair = np.nan
        if len(lr) > 504:
            rv60 = float(lr.iloc[-60:].std() * math.sqrt(252))
            bs_fair = float(bs_price(S0, ch.K, T0, 0.98 * rv60, 1, rr))
            f = jl.fit_merton(lr.iloc[-504:].to_numpy())
            if f:
                merton_fair = float(jl.merton_price(S0, ch.K, T0, rr, f["sigma"], f["lam"], f["mu_j"], f["delta"], call=True))
        done[key] = dict(rec, contract=ch.symbol, K=ch.K, expiry=ch.exp, S0=S0, entry_day=d0, exit_day=d1, p0=p0, p1=p1,
                         stale_days=stale, split_suspect=bool(abs(np.log(rawmove / adjmove)) > 0.15) if np.isfinite(adjmove) else True,
                         call=(p1 - p0 - OPT_SPREAD * (p0 + p1)) / p0, call_3pct=(p1 - p0 - 0.03 * (p0 + p1)) / p0,
                         bs_fair=bs_fair, merton_fair=merton_fair)
        pickle.dump(done, open(cache, "wb"))
    return pd.DataFrame(list(done.values()))


# ------------------------------------------------------------------------------------------- 5. where Merton and BS differ


def price_gap_table() -> pd.DataFrame:
    """Merton vs Black-Scholes price of the option shapes SharkFin's research has used, at SPY's latest fitted
    jump parameters and the same total volatility, so the only difference is fat tails."""
    from research import jump_lab as jl
    f = pd.read_pickle(LAB / "fits_spy.pkl").dropna().iloc[-1]
    jv = f["lam"] * (f["mu_j"] ** 2 + f["delta"] ** 2)
    tot = math.sqrt(f["sigma"] ** 2 + jv)
    S, r = 100.0, 0.04
    shapes = [("8-month at-the-money call (Breakout calls)", 240, 1.00, True),
              ("1-month at-the-money put (Dive Zone short put)", 30, 1.00, False),
              ("1-month 5% out-of-the-money put (hedge / put selling)", 30, 0.95, False),
              ("1-month 10% out-of-the-money put (crash hedge)", 30, 0.90, False),
              ("Same-day 1.5% out-of-the-money put (0DTE fly wing)", 1, 0.985, False)]
    rows = []
    for name, days, m, call in shapes:
        T = days / 365
        b = float(jl.bs_price(S, S * m, T, r, tot, call))
        mp = float(jl.merton_price(S, S * m, T, r, f["sigma"], f["lam"], f["mu_j"], f["delta"], call))
        rows.append(dict(option=name, black_scholes=b, merton=mp, merton_vs_bs=mp / b - 1 if b > 1e-9 else np.nan))
    return pd.DataFrame(rows).assign(fit_date=str(f.name.date()), total_vol=tot, lam=f["lam"], mu_j=f["mu_j"], delta=f["delta"])


# ------------------------------------------------------------------------------------------- driver


def main(what: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
    if what in ("gate", "all"):
        df = gate_study()
        df.to_csv(OUT / "gate.csv", index=False)
        print(df.round(3).to_string())
        pl = placebo()
        json.dump(pl, open(OUT / "gate_placebo.json", "w"), indent=1)
        print(pl)
    if what in ("volfc", "all"):
        df = vol_study()
        df.to_csv(OUT / "vol_forecast.csv", index=False)
        print(df.round(3).to_string())
    if what in ("shortvol", "all"):
        t, df = shortvol_study()
        t.to_csv(OUT / "shortvol_trades.csv")
        df.to_csv(OUT / "shortvol.csv", index=False)
        print(df.round(4).to_string())
    if what in ("realputs", "all"):
        df = realputs_study()
        df.to_csv(OUT / "realputs_trades.csv", index=False)
        sm = realputs_summary(df)
        sm.to_csv(OUT / "realputs.csv", index=False)
        print(sm.round(4).to_string())
    if what in ("breakout", "all"):
        df = breakout_real()
        df.to_csv(OUT / "breakout_real_calls.csv", index=False)
        print(df.drop(columns=[c for c in ("contract",) if c in df]).round(3).to_string())
    if what in ("gap", "all"):
        df = price_gap_table()
        df.to_csv(OUT / "price_gap.csv", index=False)
        print(df.round(4).to_string())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
