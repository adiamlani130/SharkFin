# Strategy check, Dec 19 2026

No strategy rule was changed. Prices through Dec 18 2026, point-in-time S&P 500 members, 0.1% cost per side.

## Fresh data

The published record ends Nov 6 2026. The 29 sessions after it (Nov 9 - Dec 18) were never used for any choice:

| | Nov 9 - Dec 18 2026 | Oct 2021 - Nov 6 2026 |
|---|---|---|
| Dive Zone | +9.1% | 26.5%/yr, Sharpe 1.14, worst -21.2% |
| Tech Breakout Rider | -1.0% | 28.9%/yr, 0.95, -30.6% |
| 70/30 plan | +6.0% | 28.0%/yr, 1.21, -18.4% |
| SPY | -0.8% | 12.5%/yr, 0.56, -24.5% |

29 days is far too short to prove anything. `earnings_misses.csv` now runs to Dec 18 2026 (98% of the rebuilt 2026
misses matched the old file).

## Twelve ideas, rules fixed before seeing results

One textbook setting each, signal at the close, trade at the next open. To pass on 2006 - Oct 2021, an idea had to beat
the plan's Sharpe (1.09) with no more than 2 points less return, or, as a 20% third sleeve, lift it by 0.05. Only ideas
that passed were graded on the later years.

| Idea | 2006 - Oct 2021 | Plan + 20% of it |
|---|---|---|
| Current 70/30 plan | 16.7%/yr, 1.09, -19.3% | |
| Risk-adjusted momentum, top 20 | 7.2%, 0.46, -28.3% | 1.01 |
| 52-week-high leaders, top 20 | 7.6%, 0.56, -23.2% | 1.04 |
| Low-volatility half, then momentum | 8.4%, 0.47, -47.1% | 1.01 |
| Multi-asset trend, 8 ETFs | 5.5%, 0.62, -12.9% | 1.08 |
| Sector momentum, top 3 | 8.1%, 0.55, -23.1% | 1.03 |
| 2x Nasdaq above its 200-day | 20.1%, 0.68, -51.7% | 1.00 |
| Dual momentum, SPY / gold | 9.1%, 0.53, -30.4% | 1.10 |
| Breakout Rider on the whole S&P 500 | 11.2%, 0.63, -23.0% | 1.03 |
| Plan, volatility capped at 15% | 14.9%, 1.04, -19.3% | |
| Dive Zone idle cash in momentum | 14.7%, 0.92, -16.9% | |
| **Dive Zone idle cash half SPY, half gold** | **16.1%, 1.13, -15.2%** | |
| Plan, equal-risk weights | 16.9%, 1.09, -19.9% | |

The gold version graded at 30.0%/yr, Sharpe 1.32, worst -19.0% (plan: 28.0%, 1.21, -18.4%). **Not adopted**: in a 21-day
block bootstrap the chance that the Sharpe gain is zero or less is 35% (pick), 16% (grade) and 21% (all years), and it
trailed in 2013-21 (16.5% against 21.1%). One narrow pass out of 12 tries is what luck alone would often give. Its cash
was modelled on close-to-close prices, rebalanced daily without extra cost, so it is slightly flattered too.

## Breakout Rider without hindsight

Its universe is today's tech list. The same rules on every S&P 500 stock of the date: 23.3%/yr, Sharpe 0.81, worst
-25.1% on the graded years (published: 28.9%, 0.95, -30.6%).
