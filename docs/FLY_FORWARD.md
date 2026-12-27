# QQQ 0DTE iron fly: forward test (Dec 27 2026)

Research only. Rule frozen exactly as picked on 2024 in the Sharpe-2 hunt (docs/SHARPE_HUNT.md section 4): at 09:45
New York sell the at-the-money same-day QQQ call and put, buy wings 1.5% away, hold to the close, only when the prior
close's GEX (SqueezeMetrics DIX.csv) is positive, 2% of the account at risk per trade. Real Alpaca/OPRA 5-minute
trade bars. Code: `sharkfin/fly_forward.py` (re-uses `sharkfin/options_lab.py` unchanged). The rebuild reproduces the
original numbers exactly (2025 to Nov 13 2026: Sharpe 1.99 / 1.64 / 1.17 at 1.5 / 3 / 5 cents a leg).

## Results

| Window | Days | Trades | Win | Return | Sharpe 1.5c | Sharpe 3c | Sharpe 5c |
|---|---|---|---|---|---|---|---|
| Pick, 2024 | 228 | 227 | 61% | +19% | 1.28 | 0.81 | 0.19 |
| Original test, Jan 2025 to Nov 13 2026 | 469 | 451 | 63% | +81% | 1.99 | 1.64 | 1.17 |
| **New forward, Nov 16 to Dec 24 2026** | **28** | **22** | **55%** | **-1.9%** | **-0.69** | **-0.94** | **-1.26** |
| Full 2025 to Dec 24 2026 | 497 | 473 | 62% | +77% | 1.79 | 1.45 | 0.99 |

Forward-window return at 3c / 5c: -2.5% / -3.2%. Full-record return at 3c / 5c: +58% / +36%.

Without the GEX switch (trade every day) the new window lost 8.1% (Sharpe -3.0): GEX was negative on 6 of the 28 days
and those were mostly losers, so the switch did its job.

## Is 28 days enough?

No. The standard error of a Sharpe ratio measured over n days is about sqrt(252/n), so about 3 here: -0.7 is well
inside the noise around 2. It is a weak start, not a refutation. Several months of new data (about 120+ days) are
needed before a forward Sharpe says much.

Caveats as before: trade bars, not bid/ask, so real fills decide it; half days (Nov 27, Dec 24) are settled at the
15:55 bar like the original lab, though options stop trading at 13:00 (both days were small).
