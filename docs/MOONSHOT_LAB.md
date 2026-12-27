# Moonshot lab: deep-tech plays graded on the last 1-3 years (Dec 2026)

Research only (`research/moonshot_lab.py`, tables in `docs/moonshot_lab/`). The one app change in this PR is
the Playbook's "best year" line (see the end).

**The question.** Tech Breakout Rider made +55% in 2026 (published, to Dec 18; +66% in a fresh rerun to Dec 24),
its best year since its out-of-sample grade began in 2021. But it trades S&P 500 tech and communication stocks,
so it also buys Disney, Fox, Verizon and AT&T. Can a strategy built on deep-tech moonshots (AI chips, quantum,
space, nuclear, robots, drones, gene editing ...) do better over the last 2-3 years, and above all the last year?

**Short answer.** Not reliably. Over the last year (Dec 2025 - Dec 2026) the moonshot themes crashed: 62% of
the 121 deep-tech stocks fell, and the median quantum, nuclear, space, drone, battery, flying-taxi and bitcoin
stock lost 33-73%. Only AI chips & memory (median +23%) held up. Theme ETFs mostly lost too (NLR -34%, URA -31%,
ARKK -4%, UFO +4%). The app's Breakout Rider (+63% over the last 12 months) beat every ETF, every leveraged
ETF and every theme basket. Two rules on the deep-tech list beat it over the last year, and both come with
big catches (below).

## What was tested

* **121 deep-tech stocks in 15 themes**, following the app's own Speculation Radar themes plus the well-known
  names in each theme, including the flops (SPCE, QS, CHPT, PLUG, LAZR, DNA, WOLF ...).
* **32 theme ETFs** (SMH, ARKK/ARKX/ARKQ/ARKG, QTUM, UFO, NLR, URA, NUKZ, BOTZ, AIQ, SHLD, IBIT, WGMI ...) and
  **11 real leveraged ETFs** (TQQQ, SOXL, TECL, USD, NVDL, FNGU ...), held and with trend switches.
* **Rules on the deep-tech list:** equal-weight baskets (whole list and each theme), monthly momentum (top
  5/10/20 by 3/6/12-month gain, with and without a QQQ 200-day switch: an 18-setting grid), theme rotation
  (hold the best 2-3 themes), theme-ETF momentum, and the app's own Breakout Rider engine run on the deep-tech
  list (12-setting grid: 5/10/15 slots, 20/40-day high, QQQ or SMH switch).
* Every rule decides at a close and trades the next session; 0.10% cost a side on stocks, 0.02% on ETFs.

## Results (last 1 / 2 / 3 years to Dec 24 2026, yearly rates)

| Strategy | Last 1y | Worst drop 1y | 2y /yr | 3y /yr | 3y Sharpe | 2022 |
|---|---|---|---|---|---|---|
| Breakout Rider engine on the deep-tech list, **5 slots** | **+96%** | -45% | +84% | +89% | 1.16 | -15% |
| Momentum: top 10 deep-tech by 6-month gain, monthly, no switch | +78% | -44% | +74% | +72% | 1.06 | -50% |
| **Tech Breakout Rider (the app, as is)** | **+63%** | **-29%** | +48% | +47% | **1.26** | -26% |
| 50% app Breakout + 50% deep-tech Breakout (10 slots) | +61% | -34% | +56% | +58% | 1.24 | -24% |
| Basket: AI chips & memory (23 names, equal weight) | +60% | -52% | +77% | +61% | 1.10 | -32% |
| SOXL (3x chips), only while SMH is over its 200-day | +57% | **-77%** | +84% | +40% | 0.82 | -64% |
| Breakout Rider engine on the deep-tech list (10 slots) | +53% | -41% | +58% | +63% | 1.07 | -21% |
| Breakout Rider, app list without media/telecom | +51% | -33% | +50% | +41% | 1.12 | -22% |
| SMH (semiconductor ETF) | +24% | -40% | +38% | +38% | 0.88 | -34% |
| QQQ | +10% | -20% | +16% | +19% | 0.71 | -33% |
| Whole deep-tech basket, equal weight | -5% | -51% | +39% | +59% | 1.10 | -48% |
| ARKK | -4% | -31% | +15% | +13% | 0.40 | -67% |
| TQQQ held | 0% | -53% | +17% | +30% | 0.67 | -79% |
| SOXL held | -11% | **-90%** | +22% | +9% | 0.70 | -86% |
| Basket: quantum | -45% | -64% | +10% | +103% | 1.15 | -75% |
| Basket: nuclear | -60% | -73% | -7% | +22% | 0.56 | +2% |

Full list (70 lines) in `docs/moonshot_lab/results.csv`, calendar years in `by_year.csv`.

## The catches

1. **The list knows the answer.** Picking "deep tech" in December 2026 means picking what worked in 2023-25.
   The whole list held equal weight made +59% a year over 3 years, about 3x QQQ, without any rule. Rules on it
   inherit that hindsight. Stocks that went to zero and left Yahoo are missing, which flatters it more.
2. **The best result is fragile.** Breakout Rider on the deep-tech list (10 slots) made +53% last year. Drop
   any one theme from the list, even a losing one like batteries, and it falls to +9% to +57%, typically about
   +25%. Without the year's 5 best stocks (TWST, RLAY, ABCL, DELL, SNDK) it made +19%; without the best 10, -8%.
   Its gains came from INTC +156%, PL +98%, TWST +69%, FCEL +61%: lucky slot timing, not a theme call.
   The 12-setting grid's median made +32% last year (5-slot versions: +29% to +96%).
3. **Momentum without a switch has huge drops.** Top 10 by 6-month gain lost 50% in 2022 and 59% at worst over
   3 years. The grid median (no switch) made +25% last year, so the +78% line is one of the lucky settings. The
   QQQ 200-day switch kills it: it whipsawed in the April 2025 and Oct-Nov 2026 drops (top 10 with switch: 0%).
4. **Leverage is a trap at these volatilities.** SOXL fell 90% from its June 2026 high in the Oct-Nov chip
   selloff (SMH fell 39%). NVDL lost 61% last year while NVIDIA fell about 20%. Even with the 200-day switch,
   SOXL had a -77% drop. 3x held lost 79-86% in 2022.
5. **The moonshot cycle turned in 2026.** Quantum made +986% in 2024 and lost 37% in 2026; drones +632% then
   -41%; nuclear doubled two years running, then -56%. The themes that "go insane" also give most of it back.

## On Disney and the other non-tech names

About 1 in 5 Breakout Rider trades since 2024 were media and telecom stocks (DIS, FOX, VZ, T, CHTR, TMUS), and
most of them were small wins or losses. Removing them (keeping GOOGL, META, NFLX) did *not* help: 2026 fell
from +66% to +53% and the 3-year rate from 47% to 41%, because with 10 slots a different stock fills the gap
and the timing changes. 2022 improved slightly (-22% vs -26%). Not worth changing the app on this evidence.

## What I'd actually do

* **Keep Breakout Rider as the AI-tail play.** Over the last year it already rode the part of AI that worked
  (SanDisk +323%, Micron +93%, Seagate +64%, Lam, KLA, Teradyne, Corning) and cut the losers with its EMA exit.
  It had the smallest drop of anything above +20%.
* **If you want more deep-tech exposure:** put part of the Breakout money in the same rules run on the
  deep-tech list (the 50/50 line: +61% last year, +58% a year over 3 years, Sharpe 1.24, worst drop -34%).
  That is the honest best: it adds about 11 points a year over 3 years at the same Sharpe, but it rests on a
  list picked with hindsight, and point 2 says expect closer to +25-30% in a normal year from that half.
* **Skip** the leveraged ETFs, theme ETFs, and buying a moonshot theme basket: none beat Breakout Rider over 1,
  2 or 3 years once drops are counted.

## App change in this PR

The Strategy Playbook now shows each strategy's best year since 2021 and its last 12 months on the overview
cards, plus a "best year" card on the Breakout Rider tab: "+54.9% in 2026 so far (to Dec 18) ... against
+10.7% for QQQ", worked out from the shipped daily returns, so it updates when those are refreshed.

Re-run: `python -m research.moonshot_lab .lab8` (downloads ~400 tickers from Yahoo the first time, ~1 minute).
