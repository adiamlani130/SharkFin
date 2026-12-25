# QQQ lab (Dec 25 2026): can a Nasdaq-100 version beat what SharkFin runs now?

Research only. The live strategies are unchanged. Code: `research/qqq_lab.py`, tests: `tests/test_qqq_lab.py`,
tables: `docs/qqq_lab/`.

## The short answer

**No QQQ strategy beat the app's two strategies.** Over the last 1, 3 and 5 years, Dive Zone and Tech Breakout Rider
(and the app's 70/30 mix of them) still have the best mix of return and risk. Plain QQQ made 10% in the last year,
19%/yr over 3 years and 13%/yr over 5. Dive Zone made 26%, 40%/yr and 26%/yr over the same windows.

The things that looked better than QQQ recently mostly did it through **a few lucky stretches** (buying the quick
V-shaped rebounds after the Aug 2024, April 2025 and March 2026 scares) or through **leverage** (which loses 80-95% in a 2022- or 2008-style fall).

One small idea is worth keeping in mind: **parking Dive Zone's idle cash in QQQ instead of SPY**. It made about 3
points a year more on the 2006-2021 history, but it is a wash on the last 1-5 years and it deepens the worst fall
(-25% vs -17%). It is not worth changing the app for on this evidence.

## How it was tested (so the numbers can be trusted)

- Every rule decides at a day's close and trades at the next open, except Dive Zone and Breakout, which use the app's
  own engine. Costs: 1 bp a side for QQQ and the leveraged funds, 10 bps a side for single stocks (as in the app).
- Dive Zone re-run on fresh data matches the published grade exactly (26.5%/yr, Sharpe 1.14, Oct 2021 - Nov 6 2026).
- Where a rule has settings to choose, they were chosen on **2006 - Oct 2021 only** (the same picking window the app
  uses). The 1-, 3- and 5-year windows were never used to pick anything.
- Leveraged funds are modelled from QQQ's daily moves, less the 0.95% fee and the cost of borrowing the extra
  exposure. The model tracks the real funds closely: QLD 24.6%/yr modelled vs 23.8% real since 2006, TQQQ 40.9% vs
  39.3% since 2010, daily correlation 0.996 and 0.999. So 2x/3x results back to 2006 are realistic.
- The option version is a Black-Scholes model priced at VXN + 1 point. Checked against 25 real QQQ ~6-month call
  trades from Alpaca (Feb 2024 - Sep 2026): real prices were a median **5% below** the model, so the option results
  are, if anything, a little pessimistic.
- Two luck checks on every row: **"Beat QQQ in rolling 12 months"** (the share of every 12-month span since 2006 in which
  the rule grew more than QQQ) and **"t vs QQQ (5y)"** (above about 2 would be hard to get by luck; nothing reached it).

A rule of thumb for the short windows: over one year, a Sharpe ratio has a margin of error of about plus or minus 1.
Over three years it is about plus or minus 0.6. So most 1-year differences in the table below are noise.

## Results

Return per year (Sharpe in brackets) and worst fall. Windows end Dec 24 2026. "Pick" is Jan 2006 - Oct 2021.

| Strategy | Last 1 year | Last 3 years | Last 5 years | Pick 2006-2021 | Worst fall, 5y | Beat QQQ, rolling 12m | Verdict |
|---|---|---|---|---|---|---|---|
| QQQ buy and hold | 10% (0.36) | 19% (0.71) | 13% (0.46) | 16% (0.73) | -35% | | benchmark |
| SPY buy and hold | 9% (0.38) | 17% (0.81) | 11% (0.47) | 10% (0.54) | -24% | 23% | |
| **Dive Zone (app)** | **26% (0.85)** | **40% (1.51)** | **26% (1.12)** | 17% (1.09) | **-21%** | 53% | the one to beat |
| **Tech Breakout Rider (app)** | **63% (1.27)** | **47% (1.26)** | **29% (0.94)** | 15% (0.80) | -30% | 53% | the one to beat |
| **App mix 70/30** | 38% (1.16) | 43% (1.59) | 28% (**1.20**) | 17% (1.09) | **-18%** | 56% | best risk-adjusted |
| Dive Zone, idle cash in QQQ | 23% (0.75) | 38% (1.38) | 26% (1.06) | 20% (1.11) | -23% | 67% | wash recently |
| Dive Zone, cash + switch on QQQ | 24% (0.79) | 38% (1.39) | 27% (1.09) | 20% (1.12) | -22% | 66% | wash recently |
| Breakout Rider, idle cash in QQQ | 61% (1.22) | 48% (1.25) | 28% (0.90) | 19% (0.91) | -35% | 55% | wash recently |
| Mix 70/30, both idle cash in QQQ | 35% (1.05) | 42% (1.47) | 28% (1.11) | 20% (1.11) | -23% | 67% | wash recently |
| QQQ 200-day switch | 3% (0.05) | 14% (0.61) | 12% (0.55) | 11% (0.66) | -19% | 16% | no |
| QQQ jump-share gate (PR #41) | -3% (-0.32) | 18% (0.81) | 16% (0.88) | 8% (0.47) | -15% | 30% | no (2022 luck) |
| QQQ fear buyer (VIX > 30, hold 6 months) | 38% (1.68) | 35% (1.64) | 16% (0.64) | 10% (0.57) | -35% | 32% | luck (3 quick rebounds) |
| QQQ overnight only | 8% (0.30) | 15% (0.76) | 3% (0.04) | 6% (0.47) | -30% | 16% | no |
| 50% Dive Zone / 50% QQQ 200-day | 14% (0.57) | 27% (1.21) | 19% (0.97) | 14% (0.96) | -18% | 43% | no |
| Momentum leaders, tech list (top 10) | 0% (0.30) | 17% (0.49) | 8% (0.29) | 15% (0.72) | -55% | 44% | no |
| 2x QQQ held (like QLD) | 9% (0.34) | 28% (0.69) | 14% (0.44) | 25% (0.71) | -63% | 75% | more return, far more risk |
| 3x QQQ held (like TQQQ) | 2% (0.35) | 33% (0.70) | 11% (0.45) | 30% (0.72) | -81% | 71% | more return, far more risk |
| 2x QQQ with 200-day switch | -3% (0.03) | 20% (0.58) | 17% (0.53) | 18% (0.64) | -37% | 61% | no |
| 3x QQQ with 200-day switch | -11% (0.04) | 24% (0.59) | 20% (0.54) | 23% (0.65) | -52% | 63% | no |
| QQQ 6-month calls, 25% of money, 200-day switch (model) | 4% (0.11) | 15% (0.50) | 10% (0.36) | 13% (0.63) | -30% | 44% | no |

The NQ lab's whole swing catalogue (11 rules, VIX versions included), re-run on daily QQQ with each rule's best
2006-2021 setting, is in `docs/qqq_lab/nq_catalogue.csv`. None beat QQQ over the last 3 or 5 years on return; the best
5-year Sharpe was the Donchian breakout with a VIX cap (12%/yr, Sharpe 0.70, worst fall -10%), safer than QQQ but not
more profitable. IBS reversion, the NQ lab's best rule, made 15% in the last year but only 9%/yr over 3 years.

Year by year since 2018 is in `docs/qqq_lab/by_year.csv`.

## What each finding means, in plain words

**1. The app's strategies already are the "bullish on tech" bet, done more safely.** Breakout Rider only buys tech
stocks and only while QQQ's trend is up. Dive Zone held lots of chip and AI names in 2024-26. That is why both beat
QQQ by a wide margin in the last 3 years. A QQQ timing rule can only ever match QQQ's own gains minus the days it sits
out; the app's stock picking is where the extra return comes from.

**2. Dive Zone with idle cash in QQQ: better on old history, not better lately.** On 2006-2021 it made 19.6-19.8%/yr vs
17.2% (Sharpe 1.11-1.12 vs 1.09) and beat QQQ in 66-67% of 12-month spans vs 53%. On the last 1-5 years it made
about the same or a little less (5-year Sharpe 1.06-1.09 vs 1.12) and its worst fall was deeper (-22 to -25% vs -21%,
and -25% vs -17% on 2006-2021). Why: QQQ beat SPY by a lot before 2021 but by little in 2025-26, and QQQ falls harder
when Dive Zone's idle cash is most exposed. Same story for Breakout Rider with idle cash in QQQ. Not worth a change.

**3. Leverage is the only way to beat QQQ's raw return, and it is not worth it.** 3x QQQ made 30%/yr on 2006-2021 and
33%/yr over the last 3 years, but it lost 81% in 2022 (and 95% in 2008). Over the last 5 years it made 11%/yr, less
than plain QQQ, because the 2022 hole took years to climb out of. The 200-day switch cuts the falls (to -52% for 3x)
but costs too much in choppy years: over the last year it lost 11% while QQQ gained 10%. Dive Zone beat all leveraged versions
on Sharpe in every window.

**4. The VIX fear buyer's great 1-3 years is a handful of events.** It bought QQQ after VIX closed over 30 in Aug 2024,
April 2025 and March 2026, and each time the market bounced fast (the last year's gain is almost all April-May 2026).
On 2006-2021, when panics often kept going (2008), it made 10%/yr vs QQQ's 16%. Luck of the recent tape, not a strategy.

**5. The jump-share gate (PR #41) does not carry over to QQQ.** Its decent 5-year number comes from sitting out most of
2022. On 2006-2021 it made 8%/yr vs 16% for QQQ, and it lost 3% in the last year.

**6. Options don't add anything here.** Holding ~6-month QQQ calls with a quarter of the money (about 1.7x QQQ
exposure) behind the 200-day switch lagged QQQ in every window. Time decay plus the switch's false alarms ate the
extra exposure. (The Breakout calls card from PR #41 is a different, stock-level idea and is not affected.)

**7. Overnight-only QQQ** made money in 2024-26 but lost badly in 2022 and is far behind QQQ over 5 years. The before-
open earnings edge from the all-hours lab works on single stocks, not on QQQ, so it isn't re-tested here.

## Gaps

- **GEX rules were skipped.** The SqueezeMetrics GEX file can't be downloaded from this environment. Earlier labs found
  GEX filters did not beat unfiltered rules out of sample, so this is unlikely to change the answer.
- Dive Zone and Breakout keep the small survivorship bias the app's own grades have (Breakout's tech list comes from
  today's sector table).
- This tests SharkFin's ideas on QQQ; it is not a search of every possible tech strategy. Searching more rules on the
  same history would only raise the odds of finding one that worked by luck.
