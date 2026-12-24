"""Your own Strategy Lab rules, checked every day on your watchlist and holdings (Dashboard card and phone alerts).

The saved strategy is the Lab's rule set (``builder``) under the ``my_swing_strategy`` list. A stock reads "buy" when
every buy rule (or any, if the strategy says ANY) is true at the last close, and "sell" when any sell rule is.
"""
from __future__ import annotations

import pandas as pd

from . import builder, data

LIST = "my_swing_strategy"


def saved(rows: list) -> dict | None:
    """The strategy dict from a saved list, or None."""
    r = rows[0] if rows and isinstance(rows[0], dict) else {}
    s = r.get("rules")
    return s if isinstance(s, dict) and s.get("entry") else None


def readings(s: dict, symbols) -> pd.DataFrame:
    """One row per symbol with today's reading: "Buy", "Sell" or "" (neither), from 2 years of daily prices."""
    mkt = data.market_history("2y")
    market = mkt["Close"] if not mkt.empty else None
    rows = []
    for sym in dict.fromkeys(symbols):
        h = data.history(sym, "2y")
        if len(h) < builder.warmup(s) + 2:
            continue
        entry, exit_ = builder.signals(h, s, market)
        buy, sell = bool(entry.iloc[-1]), bool(exit_.iloc[-1])
        rows.append({"Symbol": sym, "Reading": "Buy" if buy and not sell else "Sell" if sell else "",
                     "As of": h.index[-1]})
    return pd.DataFrame(rows, columns=["Symbol", "Reading", "As of"])
