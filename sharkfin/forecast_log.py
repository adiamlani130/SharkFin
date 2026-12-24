"""The Forecasts page's live record: every forecast shown is saved once a day per stock and timeframe, then graded
when its date arrives (did the price land in the 8-in-10 range, did it go the way the odds said). Reports inside a
forecast are graded too: how big the report-day move was against the size from past reports and from options."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data, store

NAME = "forecast_log"
KEEP = 4000


def record(symbol: str, horizon: int, res, report_day: str | None = None) -> bool:
    """Save today's forecast for this stock and timeframe unless one is saved already."""
    today = str(pd.Timestamp.now().normalize().date())
    rows = store.app_load(NAME)
    if any(r.get("symbol") == symbol and r.get("horizon") == horizon and r.get("made") == today for r in rows):
        return False
    end = res.at(horizon)
    sz = getattr(res, "event_sizes", {}) or {}
    rows.append({"symbol": symbol, "horizon": horizon, "made": today, "due": str(res.dates[-1].date()),
                 "price": round(res.last_price, 4), "low80": round(end["low80"], 4), "high80": round(end["high80"], 4),
                 "middle": round(end["expected"], 4), "prob_up": round(end["prob_up"], 4), "report_day": report_day,
                 "drawn_sd": None if not np.isfinite(sz.get("drawn", np.nan)) else round(sz["drawn"], 4),
                 "options_sd": None if not np.isfinite(sz.get("options", np.nan)) else round(sz["options"], 4)})
    return store.app_save(NAME, rows[-KEEP:])


def graded(rows: list | None = None) -> pd.DataFrame:
    """Forecasts whose date has passed, with the outcome."""
    rows = store.app_load(NAME) if rows is None else rows
    today = pd.Timestamp.now().normalize()
    due = [r for r in rows if pd.Timestamp(r["due"]) < today]
    if not due:
        return pd.DataFrame()
    out = []
    for sym in sorted({r["symbol"] for r in due}):
        h = data.history(sym, "2y")
        if h.empty:
            continue
        c = h["Close"]
        c.index = c.index.tz_localize(None) if c.index.tz is not None else c.index
        for r in (x for x in due if x["symbol"] == sym):
            after = c.loc[:pd.Timestamp(r["due"])]
            if after.empty:
                continue
            px = float(after.iloc[-1])
            row = {"Stock": sym, "Made": r["made"], "Days": r["horizon"], "Start": r["price"], "Ended": px,
                   "In 8-in-10 range": r["low80"] <= px <= r["high80"],
                   "Odds said up": r["prob_up"] >= 0.5, "Went up": px > r["price"], "Report move": np.nan,
                   "Size from past reports": r.get("drawn_sd"), "Size from options": r.get("options_sd")}
            if r.get("report_day"):
                d = pd.Timestamp(r["report_day"])
                i = c.index.searchsorted(d)
                if 0 < i < len(c) and c.index[i] <= pd.Timestamp(r["due"]):
                    row["Report move"] = float(np.log(c.iloc[i] / c.iloc[i - 1]))
            out.append(row)
    return pd.DataFrame(out)


def summary(g: pd.DataFrame) -> dict:
    """Headline numbers for the graded forecasts."""
    if g.empty:
        return {}
    s = {"n": len(g), "in_range": float(g["In 8-in-10 range"].mean()),
         "direction": float((g["Odds said up"] == g["Went up"]).mean())}
    rep = g.dropna(subset=["Report move"]).drop_duplicates(["Stock", "Report move"])
    for k, col in (("drawn", "Size from past reports"), ("options", "Size from options")):
        x = rep.dropna(subset=[col])
        if len(x) >= 3:  # mean squared error of the size against the actual move (lower is better)
            s[f"{k}_err"] = float(np.sqrt(((x["Report move"].abs() * np.sqrt(np.pi / 2) - x[col]) ** 2).mean()))
            s[f"{k}_n"] = len(x)
    return s
