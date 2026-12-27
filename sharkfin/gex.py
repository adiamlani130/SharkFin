"""GEX (dealer gamma) next to the VIX: how big a move to expect, not which way.

GEX is SqueezeMetrics' daily estimate of the S&P 500 options dealers' gamma (``data.gex_history``). When it is high,
dealers hedge against the market's moves and damp them; when it is low or negative their hedging adds to the moves.
The VIX says how big a move options are pricing; GEX says whether the plumbing is likely to cushion or amplify it.

What was tested (docs/GEX_IN_APP.md, research/gex_app_check.py), S&P 500 May 2012 - Dec 2026, settings fixed on
2012-2020 and checked once on 2021-2026:

* Size of the next day's move: it held. On days after GEX was in its bottom fifth of the past year the S&P moved
  0.72x the VIX's implied daily move in 2021-26 (0.79x in 2012-20); after the top fifth, 0.48x (0.43x). Odds of a 2%+
  drop the next day: 7.1% vs 0.8% (8.1% vs 0.9%). GEX adds to the VIX, but modestly: the two are linked (correlation
  -0.65); in the high and low VIX bands, low GEX still meant bigger moves and more 2% drops (not in the middle band);
  as a forecast of the next day's move size it lifts out-of-sample R2 a little (0.093 -> 0.101), and next to VIX1D
  (2023-26) it adds almost nothing on size but still flags the drop-prone days.
* Direction: no tradeable signal. Low-GEX days were followed by slightly higher average returns (t = 1.8), with far
  bigger swings. Earlier labs found GEX filters did not help Dive Zone, Breakout Rider or the NQ strategies, and the
  0DTE iron fly's GEX switch is still in paper testing.

So the app shows GEX as a context line beside the VIX: a cushion / normal / amplified label, a GEX-adjusted typical
move for the next session, and the historical odds of a 2% drop for today's VIX band and GEX band.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

LOOKBACK = 252          # GEX is read as a percentile against the past year, never the whole history
LOW, HIGH = 0.2, 0.8    # bottom / top fifth of the past year
VIX_BANDS = (0.5, 0.8)  # VIX percentile cut-offs: below 0.5 = low, 0.5-0.8 = middle, above 0.8 = high
BIG_DROP = -0.02
STALE_DAYS = 6          # calendar days after which the latest GEX reading is called out as old

REGIMES = {"low": ("Amplified", "neg"), "mid": ("Normal", "neu"), "high": ("Cushioned", "pos")}


def trailing_pct(x: pd.Series, n: int = LOOKBACK) -> pd.Series:
    """Where each value sits among the ``n`` values before it (0 = lowest, 1 = highest). Trailing only."""
    a = x.to_numpy(float)
    out = np.full(len(a), np.nan)
    for i in range(n, len(a)):
        w = a[i - n:i]
        w = w[np.isfinite(w)]
        if np.isfinite(a[i]) and len(w) > n // 2:
            out[i] = (w < a[i]).mean()
    return pd.Series(out, index=x.index)


def band(p: float, cuts=(LOW, HIGH)) -> str:
    if not np.isfinite(p):
        return ""
    return "low" if p < cuts[0] else "high" if p >= cuts[1] else "mid"


def table(gex: pd.DataFrame, vix: pd.Series | None = None) -> pd.DataFrame:
    """One row per trading day: that day's GEX percentile and band, the VIX's implied daily move at that close, and
    the next day's S&P move. A day's GEX and VIX are both known by its close, so every row only pairs what was
    known with what came after."""
    if gex is None or gex.empty or not {"price", "gex"} <= set(gex.columns):
        return pd.DataFrame()
    d = gex[["price", "gex"]].dropna().sort_index()
    d["gp"] = trailing_pct(d["gex"])
    d["next"] = d["price"].shift(-1) / d["price"] - 1
    if vix is not None and len(vix.dropna()):
        v = vix.dropna()
        v.index = pd.DatetimeIndex(v.index).tz_localize(None).normalize()
        v = v[~v.index.duplicated(keep="last")].reindex(d.index).ffill(limit=3)
        d["vix"] = v
        d["vp"] = trailing_pct(v)
        d["implied"] = v / 100 / math.sqrt(252)
    d["gb"] = d["gp"].map(band)
    if "vp" in d:
        d["vb"] = d["vp"].map(lambda p: band(p, VIX_BANDS))
    return d.dropna(subset=["gp"])


def stats(t: pd.DataFrame) -> dict:
    """Per GEX band (and VIX band x GEX band): how the next day's move compared with the VIX's implied move, and how
    often the S&P dropped 2% or more. Only days whose next day is known count."""
    t = t.dropna(subset=["next"])
    if t.empty:
        return {}
    out = {"n": len(t), "start": t.index[0], "end": t.index[-1], "by_gex": {}, "by_both": {}}
    has_vix = "implied" in t and t["implied"].notna().any()
    if has_vix:
        tv = t.dropna(subset=["implied"])
        out["ratio_all"] = float((tv["next"].abs() / tv["implied"]).mean())
    for b, g in t.groupby("gb"):
        row = {"n": len(g), "drop_odds": float((g["next"] <= BIG_DROP).mean()), "avg_move": float(g["next"].abs().mean())}
        if has_vix:
            gv = g.dropna(subset=["implied"])
            row["ratio"] = float((gv["next"].abs() / gv["implied"]).mean()) if len(gv) else np.nan
        out["by_gex"][b] = row
    if has_vix and "vb" in t:
        for (vb, gb), g in t.dropna(subset=["vp"]).groupby(["vb", "gb"]):
            out["by_both"][(vb, gb)] = {"n": len(g), "drop_odds": float((g["next"] <= BIG_DROP).mean())}
    return out


def outlook(gex: pd.DataFrame, vix: pd.Series | None = None, today: pd.Timestamp | None = None) -> dict | None:
    """The latest GEX reading and what history says it means for the next session.

    ``expected_move`` is the VIX's implied daily move at the latest close times how big the S&P's next-day moves
    have actually been, relative to that implied move, after days in the same GEX band (an average size of move, not
    a direction). ``drop_odds_both`` is how often the next day fell 2%+ when the VIX and GEX were in today's bands."""
    t = table(gex, vix)
    if t.empty:
        return None
    s = stats(t)
    last = t.iloc[-1]
    gb = last["gb"]
    regime, tone = REGIMES.get(gb, ("—", "neu"))
    gx = float(last["gex"])
    if gx < 0:
        regime, tone = "Amplified", "neg"
    age = ((pd.Timestamp(today) if today is not None else pd.Timestamp.now()).normalize() - t.index[-1]).days
    out = {"date": t.index[-1], "gex": gx, "pct": float(last["gp"]), "band": gb, "regime": regime, "tone": tone,
           "stale": age > STALE_DAYS, "age_days": int(age), "stats": s}
    row = s.get("by_gex", {}).get(gb, {})
    out["drop_odds"] = row.get("drop_odds", np.nan)
    out["ratio"] = row.get("ratio", np.nan)
    out["vs_all"] = out["ratio"] / s["ratio_all"] if s.get("ratio_all") else np.nan
    out["implied_day"] = float(last.get("implied", np.nan)) if "implied" in t else np.nan
    out["vix"] = float(last.get("vix", np.nan)) if "vix" in t else np.nan
    out["expected_move"] = out["implied_day"] * out["ratio"]
    vb = last.get("vb") if "vb" in t else None
    both = s.get("by_both", {}).get((vb, gb)) if isinstance(vb, str) and vb else None
    out["vix_band"] = vb if isinstance(vb, str) else ""
    out["drop_odds_both"] = both["drop_odds"] if both else np.nan
    out["n_both"] = both["n"] if both else 0
    return out


def band_table(s: dict) -> pd.DataFrame:
    """The evidence behind the label, for display: one row per GEX band."""
    names = {"low": "Bottom fifth (amplified)", "mid": "Middle (normal)", "high": "Top fifth (cushioned)"}
    rows = []
    for b in ("low", "mid", "high"):
        r = s.get("by_gex", {}).get(b)
        if not r:
            continue
        rows.append({"GEX vs past year": names[b], "Days": r["n"],
                     "Next-day move vs VIX's": f"{r['ratio']:.2f}x" if np.isfinite(r.get("ratio", np.nan)) else "—",
                     "Average next-day move": f"±{r['avg_move']:.2%}",
                     "Odds of a 2%+ drop": f"{r['drop_odds']:.1%}"})
    return pd.DataFrame(rows)
