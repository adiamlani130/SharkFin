"""The Shark list's live record: each month's list is saved once, then graded against SPY as time passes.

The first scan of a calendar month saves that day's Shark list (symbols and prices). ``performance`` then shows what
an equal-weight portfolio of each month's list returned until the next month's list (or today), next to SPY, so the
list builds an honest out-of-sample track record from Dec 2026 on.
"""
from __future__ import annotations

import pandas as pd

from . import data, store

NAME = "shark_history"


def history() -> list[dict]:
    """Saved months, oldest first: [{"month": "2026-12", "date": "2026-12-23", "symbols": [...], "prices": {...}}]."""
    rows = [r for r in store.app_load(NAME) if isinstance(r, dict) and r.get("month") and r.get("symbols")]
    return sorted(rows, key=lambda r: r["month"])


def record(symbols: list[str], prices: dict, asof: pd.Timestamp | None = None) -> bool:
    """Save this month's list unless one is saved already. Returns True when it saved."""
    if not symbols:
        return False
    asof = pd.Timestamp(asof or pd.Timestamp.now()).normalize()
    month = f"{asof:%Y-%m}"
    h = history()
    if any(r["month"] == month for r in h):
        return False
    spy = data.history("SPY", "5d")
    h.append({"month": month, "date": str(asof.date()), "symbols": list(symbols),
              "prices": {s: float(p) for s, p in prices.items() if s in symbols and pd.notna(p)},
              "spy": float(spy["Close"].iloc[-1]) if len(spy) else None})
    return store.app_save(NAME, h[-120:])


def performance(h: list[dict] | None = None) -> pd.DataFrame:
    """One row per saved month: the list's equal-weight return to the next list (or today) vs SPY's."""
    h = history() if h is None else h
    if not h:
        return pd.DataFrame()
    syms = tuple(sorted({s for r in h for s in r["symbols"]} | {"SPY"}))
    px = data.download_prices(syms, period="2y")
    if px.empty:
        return pd.DataFrame()
    rows = []
    for i, r in enumerate(h):
        start = pd.Timestamp(r["date"])
        end = pd.Timestamp(h[i + 1]["date"]) if i + 1 < len(h) else px.index[-1]
        win = px.loc[start:end].ffill()
        if len(win) < 2:
            continue
        rets = [(win[s].iloc[-1] / (r["prices"].get(s) or win[s].iloc[0]) - 1) for s in r["symbols"]
                if s in win and pd.notna(win[s].iloc[-1])]
        spy0 = r.get("spy") or win["SPY"].iloc[0]
        rows.append({"Month": r["month"], "Stocks": len(rets), "Shark list": float(pd.Series(rets).mean()) if rets else None,
                     "SPY": float(win["SPY"].iloc[-1] / spy0 - 1), "Through": win.index[-1].date(),
                     "Open": i + 1 == len(h)})
    out = pd.DataFrame(rows)
    if len(out):
        out["Difference"] = out["Shark list"] - out["SPY"]
    return out
