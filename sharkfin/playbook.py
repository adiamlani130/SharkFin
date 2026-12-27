"""The Strategy Playbook: SharkFin's two researched strategies, Dive Zone (swing, days) and Tech Breakout Rider
(trend, weeks to months), and how they combine.

Both are replayed on point-in-time data: the stocks that were actually in the S&P 500 on each date, 0.1% cost per
side. Breakout Rider trades the tech and communication stocks that were members at the time, including ones that
have since left. Their daily returns since 2006 ship with the app (``research_data/growth_returns.csv``), so the
page needs no download. Settings were picked on 2006 - Oct 2021; Oct 13 2021 - Dec 18 2026 is the out-of-sample
grade. Sharpe ratios are after T-bills.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import walkforward

DATA = Path(__file__).with_name("research_data") / "growth_returns.csv"
PICK = ("2006-01-03", "2021-10-12")
GRADE = ("2021-10-13", "2026-12-18")

LD, BR = "Dive Zone", "Tech Breakout Rider"
EW = "Equal-weight S&P 500 (RSP)"
COLUMNS = {LD: "dive_zone", BR: "tech_breakout_rider", "S&P 500 (SPY)": "spy", "Nasdaq-100 (QQQ)": "qqq", EW: "rsp"}
WEIGHTS = {LD: 0.7, BR: 0.3}
COLORS = {LD: "#2dd4a3", BR: "#4ea8ff", "Both (70 / 30)": "#f5a524", "S&P 500 (SPY)": "#8b95a7",
          "Nasdaq-100 (QQQ)": "#5f6b7d", "Equal-weight S&P 500 (RSP)": "#a58bd6"}

# Graded on Oct 13 2021 - Dec 18 2026 (out of sample; trade stats from the backtests' own trade lists). Re-run
# Dec 22 2026 with earnings misses to Dec 18 and Breakout Rider on the tech stocks that were members at the time.
FACTS = {
    LD: {"return": 0.280, "sharpe": 1.20, "worst": -0.212, "win": 0.64, "edge": 0.014, "avg_win": 0.053,
         "avg_loss": -0.055, "payoff": 0.97, "pf": 1.72, "trades_yr": 97, "hold": "5 days", "y2022": -0.055,
         "nov2026": -0.187, "older": "14.1% a year in 2006-12, worst drop 16%, while SPY lost half in 2008",
         "stress": "19.4% a year, Sharpe 0.83, with fills 0.25% worse on every buy and sell"},
    BR: {"return": 0.249, "sharpe": 0.85, "worst": -0.318, "win": 0.49, "edge": 0.101, "avg_win": 0.334,
         "avg_loss": -0.126, "payoff": 2.6, "pf": 2.58, "trades_yr": 30, "hold": "about 3 months", "y2022": -0.264,
         "nov2026": -0.161, "older": "6.5% a year in 2006-12"},
    "S&P 500 (SPY)": {"return": 0.120, "sharpe": 0.53, "worst": -0.245, "y2022": -0.182, "nov2026": -0.055},
    "Nasdaq-100 (QQQ)": {"return": 0.139, "sharpe": 0.51, "worst": -0.351, "y2022": -0.326, "nov2026": -0.121},
    "Both (70 / 30)": {"return": 0.280, "sharpe": 1.22, "worst": -0.195, "y2022": -0.119},
}


def load() -> pd.DataFrame:
    """Daily returns since 2006 (columns as in ``COLUMNS``, plus the daily T-bill rate ``tbill``)."""
    return pd.read_csv(DATA, index_col=0, parse_dates=True)


def sleeve(d: pd.DataFrame, name: str) -> pd.Series:
    return d[COLUMNS.get(name, name)]


def mix(d: pd.DataFrame, weights: dict, start=None, end=None) -> pd.Series:
    """Daily returns of a mix rebalanced to ``weights`` at the start of each month."""
    names = [k for k, w in weights.items() if w > 0]
    X = pd.DataFrame({k: sleeve(d, k) for k in names}).loc[start:end].dropna()
    w = np.array([weights[k] for k in names], float)
    out = []
    for _, g in X.groupby(X.index.to_period("M")):
        v = w.copy()
        for row in g.to_numpy():
            out.append(v @ (1 + row) / v.sum() - 1)
            v = v * (1 + row)
    return pd.Series(out, index=X.index, dtype=float)


def stats(r: pd.Series, rf: pd.Series) -> dict:
    """Return per year, Sharpe after T-bills, worst drop, volatility and the 2022 return."""
    r = r.dropna()
    if len(r) < 20:
        return {}
    e = (1 + r).cumprod()
    yrs = len(r) / 252
    in22 = r.index.year == 2022
    return {"Return per year": float(e.iloc[-1] ** (1 / yrs) - 1),
            "Sharpe": float((r - rf.reindex(r.index).fillna(0)).mean() / r.std() * np.sqrt(252)),
            "Worst drop": float((e / e.cummax() - 1).min()), "Volatility": float(r.std() * np.sqrt(252)),
            "2022": float((1 + r[in22]).prod() - 1) if in22.any() else np.nan,
            "Total return": float(e.iloc[-1] - 1)}


def table(d: pd.DataFrame, series: dict, start=GRADE[0], end=GRADE[1]) -> pd.DataFrame:
    rows = {k: stats(v.loc[start:end], d["tbill"]) for k, v in series.items()}
    return pd.DataFrame(rows).T


def yearly(series: dict) -> pd.DataFrame:
    """Calendar-year returns of each series."""
    return pd.DataFrame({k: (1 + v.dropna()).groupby(v.dropna().index.year).prod() - 1 for k, v in series.items()})


def best_year(r: pd.Series, start="2022-01-01") -> dict:
    """The calendar year from ``start`` on with the biggest return (a year still running counts, to its last
    day), and the last 12 months (252 sessions). The default start is the first full year of the out-of-sample
    grade."""
    last_12m = float((1 + r.dropna().iloc[-252:]).prod() - 1) if r.notna().any() else np.nan
    r = r.loc[start:].dropna()
    if r.empty:
        return {}
    y = (1 + r).groupby(r.index.year).prod() - 1
    yr = int(y.idxmax())
    return {"year": yr, "return": float(y.loc[yr]), "to": r.index[-1], "partial": yr == r.index[-1].year,
            "last_12m": last_12m}


def growth(series: dict, start=GRADE[0], end=None, amount: float = 10_000) -> pd.DataFrame:
    """What ``amount`` became in each series, from ``start``."""
    return pd.DataFrame({k: amount * (1 + v.loc[start:end].fillna(0)).cumprod() for k, v in series.items()})


def drawdowns(series: dict, start=GRADE[0], end=None) -> pd.DataFrame:
    g = growth(series, start, end, 1.0)
    return g / g.cummax() - 1


def split(amount: float, weights: dict = WEIGHTS) -> dict:
    """How ``amount`` divides across the strategies, and the size of one position in each."""
    from . import breakout_rider, leader_dip

    tot = sum(weights.values()) or 1.0
    out = {}
    for k, w in weights.items():
        sl = amount * w / tot
        per = {LD: sl / leader_dip.SLOTS, BR: sl / breakout_rider.SLOTS}.get(k, sl)
        out[k] = {"weight": w / tot, "sleeve": sl, "position": per}
    return out


def best_weights(d: pd.DataFrame, names=(LD, BR), step: float = 0.1, start=PICK[0], end=PICK[1]) -> dict:
    """The weights (in ``step`` increments) with the highest Sharpe on the picking window."""
    X = pd.DataFrame({k: sleeve(d, k) for k in names}).loc[start:end].dropna()
    rf = d["tbill"].reindex(X.index)
    k = int(round(1 / step))
    best, best_w = -np.inf, None
    for combo in _grid(len(names), k):
        w = np.array(combo) / k
        r = X.to_numpy() @ w
        s = (r - rf.to_numpy()).mean() / r.std() * np.sqrt(252) if r.std() > 0 else -np.inf
        if s > best:
            best, best_w = s, w
    return dict(zip(names, best_w))


def _grid(n: int, k: int):
    if n == 1:
        yield (k,)
        return
    for i in range(k + 1):
        for rest in _grid(n - 1, k - i):
            yield (i, *rest)


def correlations(d: pd.DataFrame, names=(LD, BR, "S&P 500 (SPY)"), start=GRADE[0], end=GRADE[1]) -> pd.DataFrame:
    return pd.DataFrame({k: sleeve(d, k) for k in names}).loc[start:end].corr()


def walk_forward_mix(d: pd.DataFrame, names=(LD, BR), step: float = 0.1) -> dict:
    """The mix with its weights re-picked every year on the three years before it (the best Sharpe), then held
    for that year."""
    X = pd.DataFrame({k: sleeve(d, k) for k in names}).dropna()
    pieces, rows = [], []
    for f in walkforward.folds(X.index):
        w = best_weights(walkforward.cut(d, f.train_end), names, step, f.train_start, f.train_end)
        r = mix(walkforward.cut(d, f.test_end), w, f.test_start, f.test_end)
        pieces.append(r)
        e = (1 + r).cumprod()
        rows.append({"Picked on": f"{f.train_start:%b %Y} - {f.train_end:%b %Y}",
                     "Used in": f"{f.test_start:%b %Y} - {f.test_end:%b %Y}",
                     **{k: float(w[k]) for k in names}, "Return": float(e.iloc[-1] - 1),
                     "Sharpe": walkforward.sharpe(r, d["tbill"])})
    r = pd.concat(pieces).sort_index()
    return {"returns": r, "folds": pd.DataFrame(rows), "stats": stats(r, d["tbill"])}


def health(d: pd.DataFrame, names=(LD, BR), spy: str = "S&P 500 (SPY)") -> pd.DataFrame:
    """The yearly health check for frozen settings: each strategy's last 12 months against SPY and against its own
    rolling 12-month returns in 2006-21. Below its 10th percentile (a worse year than 9 in 10 before) is a warning to
    re-test it, not a reason to re-tune it."""
    rows = []
    for k in names:
        r = sleeve(d, k).dropna()
        roll = (1 + r).rolling(252).apply(np.prod, raw=True) - 1
        hist = roll.loc[PICK[0]:PICK[1]].dropna()
        last = float(roll.iloc[-1])
        s_last = float((1 + sleeve(d, spy).dropna().iloc[-252:]).prod() - 1)
        pct = float((hist < last).mean())
        rows.append({"Strategy": k, "Last 12 months": last, "SPY, last 12 months": s_last, "Percentile vs 2006-21": pct,
                     "Status": "Healthy" if pct >= 0.25 else "Weak year, still normal" if pct >= 0.10 else "Re-test it",
                     "Through": r.index[-1].date()})
    return pd.DataFrame(rows)
