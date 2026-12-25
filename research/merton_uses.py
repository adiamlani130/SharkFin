"""Creative but honest uses of Merton (and Black-Scholes) outside the trading strategies. Research only.

A. ``tails``: a tail-risk meter. Each week, from the trailing two years, predict the chance of a bad day (worse
   than -3%) and a bad month (worse than -10%) three ways: a bell curve (Black-Scholes world), Merton, and plain
   counting of past bad days/months (no model). Graded on what happened next (calibration and Brier score).
B. ``shocks``: a per-stock "shock profile": does a stock's fitted jump rate predict how many shock days it has
   over the next year, better than just counting last year's shock days?
C. ``mood``: a market mood gauge from options vs Merton history, at day / week / month horizons, and whether it
   works as a confluence label on Dive Zone and Breakout Rider entries (strategies untouched).

Data cache ``.lab6/``. Run ``python -m research.merton_uses tails|shocks|mood``.
"""
from __future__ import annotations

import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from research import jump_lab as jl

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / ".lab6"
OUT = LAB / "out"
STOCKS = ["AAPL", "MSFT", "AMZN", "GOOGL", "META", "NVDA", "AMD", "INTC", "CSCO", "ORCL", "JPM", "BAC", "GS", "WFC",
          "XOM", "CVX", "COP", "JNJ", "PFE", "MRK", "UNH", "LLY", "PG", "KO", "PEP", "WMT", "HD", "MCD", "NKE", "DIS",
          "BA", "CAT", "GE", "MMM", "HON", "UPS", "T", "VZ", "NFLX", "TSLA", "ADBE", "CRM", "QCOM", "TXN", "MU", "AVGO",
          "COST", "SBUX", "F", "GM"]


def merton_cdf(x, sigma, lam, mu_j, delta, t, n_max=60):
    """P(log return over t years < x) with zero drift, as a Poisson mixture of normals."""
    k = math.exp(mu_j + 0.5 * delta ** 2) - 1
    n = np.arange(n_max + 1)
    w = stats.poisson.pmf(n, lam * t)
    m = (-0.5 * sigma ** 2 - lam * k) * t + n * mu_j
    v = sigma ** 2 * t + n * delta ** 2
    return float((w * stats.norm.cdf((x - m) / np.sqrt(v))).sum())


def normal_cdf(x, vol, t):
    return float(stats.norm.cdf((x + 0.5 * vol ** 2 * t) / (vol * math.sqrt(t))))


def series() -> dict:
    """Daily adjusted closes for the test universe (indices, ETFs, 50 big stocks)."""
    f = LAB / "uses_px.pkl"
    if not f.exists():
        import yfinance as yf
        d = yf.download(" ".join(STOCKS), start="2000-01-01", end="2026-12-25", auto_adjust=True, progress=False)["Close"]
        d.to_pickle(f)
    st = pd.read_pickle(f)
    P = pickle.load(open(LAB / "ohlcv.pkl", "rb"))["Close"]
    out = {"S&P 500 (1960-2026)": pd.read_pickle(LAB / "gspc_long.pkl")}
    for a in ["QQQ", "IWM", "EEM", "XLK", "XLF", "XLE"]:
        out[a] = P[a].dropna()
    for s in STOCKS:
        if s in st:
            out[s] = st[s].dropna()
    return out


def tail_rows(name: str, close: pd.Series, window=504, every=5) -> list[dict]:
    lr = np.log(close).diff().dropna()
    idx = lr.index
    rows, prev = [], None
    for i in range(window, len(idx) - 21, every):
        hist = lr.iloc[i - window + 1: i + 1].to_numpy()
        f = jl.fit_merton(hist, start=prev)
        if f is None:
            continue
        prev = [f["mu"], f["sigma"], f["lam"], f["mu_j"], f["delta"]]
        vol = hist.std() * math.sqrt(252)
        nxt_day = lr.iloc[i + 1: i + 6].to_numpy()                  # the next 5 days (one week of daily calls)
        nxt_month = lr.iloc[i + 1: i + 22].sum()
        m21 = pd.Series(hist).rolling(21).sum().to_numpy()[20::21]   # non-overlapping past months
        for kind, thr, t, real in (("day < -3%", math.log(0.97), 1 / 252, nxt_day),
                                   ("month < -10%", math.log(0.90), 21 / 252, np.array([nxt_month]))):
            p_n = normal_cdf(thr, vol, t)
            p_m = merton_cdf(thr, f["sigma"], f["lam"], f["mu_j"], f["delta"], t)
            p_h = float((hist < thr).mean()) if kind.startswith("day") else float((m21 < thr).mean())
            for x in real:
                rows.append(dict(asset=name, date=idx[i], kind=kind, hit=float(x < thr), p_normal=p_n, p_merton=p_m, p_count=p_h))
    return rows


def tails_study():
    cache = LAB / "tails_rows.pkl"
    rows = pickle.load(open(cache, "rb")) if cache.exists() else {}
    for name, c in series().items():
        if name in rows:
            continue
        rows[name] = tail_rows(name, c)
        pickle.dump(rows, open(cache, "wb"))
        print(name, len(rows[name]), flush=True)
    df = pd.DataFrame([r for v in rows.values() for r in v])
    df["group"] = np.where(df.asset.str.startswith("S&P"), "S&P 500 1962-2026",
                           np.where(df.asset.isin(["QQQ", "IWM", "EEM", "XLK", "XLF", "XLE"]), "6 ETFs", "50 stocks"))
    out = []
    for (g, k), x in df.groupby(["group", "kind"]):
        r = dict(group=g, kind=k, n=len(x), actual=x.hit.mean())
        for m in ("normal", "merton", "count"):
            p = x[f"p_{m}"]
            r[f"pred_{m}"] = p.mean()
            r[f"brier_{m}"] = ((p - x.hit) ** 2).mean()
            # calibration in the riskiest tenth of weeks by that model
            top = p >= p.quantile(0.9)
            r[f"top10_pred_{m}"] = p[top].mean()
            r[f"top10_actual_{m}"] = x.hit[top].mean()
        out.append(r)
    return df, pd.DataFrame(out)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 260, "display.max_columns", 40)
    what = sys.argv[1] if len(sys.argv) > 1 else "tails"
    if what == "tails":
        df, s = tails_study()
        s.to_csv(OUT / "tails.csv", index=False)
        print(s.round(4).T.to_string())


# ------------------------------------------------------------------------------------------- C. mood


def mood_frame() -> pd.DataFrame:
    """Daily S&P mood inputs, all known at the close.
    fear_premium = VIX / Merton fair vol (what options charge vs what two years of jumps-and-wiggles justify);
    calm_score = the same thing as a z-score vs its own past year. VIX z-score alone is the plain benchmark."""
    P = pickle.load(open(LAB / "ohlcv.pkl", "rb"))["Close"]
    g = pd.read_pickle(LAB / "gspc_long.pkl")
    fits = pd.read_pickle(LAB / "fits_gspc.pkl")
    fair = np.sqrt(fits["sigma"] ** 2 + fits["lam"] * (fits["mu_j"] ** 2 + fits["delta"] ** 2))
    d = pd.DataFrame(index=g.index)
    d["vix"] = P["^VIX"].reindex(d.index) / 100
    d["fair"] = fair
    d["premium"] = d.vix / d.fair
    z = lambda s: (s - s.rolling(252, min_periods=120).mean()) / s.rolling(252, min_periods=120).std()  # noqa: E731
    d["prem_z"] = z(np.log(d.premium))
    d["vix_z"] = z(np.log(d.vix))
    d["crash_odds"] = [merton_cdf(math.log(0.9), r.sigma, r.lam, r.mu_j, r.delta, 21 / 252) if np.isfinite(r.sigma) else np.nan
                       for r in fits.itertuples()]
    for h in (1, 5, 21, 63):
        d[f"fwd{h}"] = g.shift(-h) / g - 1
    return d.dropna(subset=["vix", "fair"])


def mood_study() -> tuple[pd.DataFrame, pd.DataFrame]:
    d = mood_frame()
    rows = []
    for sig in ("prem_z", "vix_z"):
        for lab, a, b in (("1992-2006", "1992", "2006"), ("2007-2026", "2007", "2026")):
            x = d.loc[a:b].dropna(subset=[sig])
            q = pd.qcut(x[sig], 5, labels=["1 calmest", "2", "3", "4", "5 most fearful"])
            for h in (1, 5, 21, 63):
                m = x.groupby(q, observed=True)[f"fwd{h}"].mean()
                rows.append(dict(signal=sig, window=lab, horizon_days=h, **{str(k): v for k, v in m.items()},
                                 spread_5_minus_1=m.iloc[-1] - m.iloc[0],
                                 rank_ic=x[[sig, f"fwd{h}"]].corr("spearman").iloc[0, 1]))
    fwd = pd.DataFrame(rows)
    # confluence on app trades: mood at the signal date, trade returns by mood fifth (thresholds from the past only)
    trows = []
    for kind, fn in (("Dive Zone", "dive_zone_trades"), ("Breakout Rider", "breakout_trades")):
        t = pd.read_csv(ROOT / "sharkfin" / "research_data" / "growth_lab" / f"{fn}.csv", parse_dates=["Signal date"])
        t = t.dropna(subset=["Return"])
        for sig in ("prem_z", "vix_z"):
            s = d[sig].reindex(t["Signal date"]).to_numpy()
            t[sig] = s
            for lab, a, b in (("2006-2016", "2006", "2016"), ("2017-2026", "2017", "2026")):
                x = t[(t["Signal date"] >= a) & (t["Signal date"] <= f"{b}-12-31")].dropna(subset=[sig])
                hi = x[sig] > 1.0
                lo = x[sig] < -1.0
                trows.append(dict(strategy=kind, signal=sig, window=lab, trades=len(x),
                                  avg_all=x.Return.mean(), n_fearful=int(hi.sum()), avg_fearful=x.Return[hi].mean(),
                                  n_calm=int(lo.sum()), avg_calm=x.Return[lo].mean(), ic=x[[sig, "Return"]].corr("spearman").iloc[0, 1]))
    return fwd, pd.DataFrame(trows)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "mood":
    fwd, tr = mood_study()
    fwd.to_csv(OUT / "mood_forward.csv", index=False)
    tr.to_csv(OUT / "mood_confluence.csv", index=False)
    print(fwd.round(4).to_string())
    print(tr.round(4).to_string())


# ------------------------------------------------------------------------------------------- B. shock profile


def shocks_study(window=504, every=63, drop=-0.05) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every quarter, per stock: predict how many days in the next year fall worse than -5%, from the trailing two
    years: bell curve, Merton, or just counting last two years' -5% days (halved). Graded on the actual count."""
    thr = math.log(1 + drop)
    rows = []
    for name, c in series().items():
        if name in ("S&P 500 (1960-2026)",):
            continue
        lr = np.log(c).diff().dropna()
        idx = lr.index
        prev = None
        for i in range(window, len(idx) - 252, every):
            h = lr.iloc[i - window + 1: i + 1].to_numpy()
            f = jl.fit_merton(h, start=prev)
            if f is None:
                continue
            prev = [f["mu"], f["sigma"], f["lam"], f["mu_j"], f["delta"]]
            vol = h.std() * math.sqrt(252)
            rows.append(dict(asset=name, date=idx[i], actual=int((lr.iloc[i + 1: i + 253] < thr).sum()),
                             normal=252 * normal_cdf(thr, vol, 1 / 252),
                             merton=252 * merton_cdf(thr, f["sigma"], f["lam"], f["mu_j"], f["delta"], 1 / 252),
                             count=(h < thr).sum() / 2))
    df = pd.DataFrame(rows)
    out = []
    for lab, x in (("all", df), ("2004-2014", df[df.date < "2015"]), ("2015-2026", df[df.date >= "2015"])):
        r = dict(window=lab, n=len(x), actual_avg=x.actual.mean())
        for m in ("normal", "merton", "count"):
            r[f"{m}_avg"] = x[m].mean()
            r[f"{m}_mae"] = (x[m] - x.actual).abs().mean()
            r[f"{m}_rankcorr"] = x[[m, "actual"]].corr("spearman").iloc[0, 1]
        out.append(r)
    return df, pd.DataFrame(out)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "shocks":
    df, s = shocks_study()
    df.to_csv(OUT / "shocks_rows.csv", index=False)
    s.to_csv(OUT / "shocks.csv", index=False)
    print(s.round(3).T.to_string())
