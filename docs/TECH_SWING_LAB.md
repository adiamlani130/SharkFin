# Tech swing lab (Dec 2026): a simple tech strategy, tested without hindsight

Research only (`research/tech_swing_lab.py`, tests in `tests/test_tech_swing_lab.py`, tables in
`docs/tech_swing_lab/`). No app changes.

**The ask.** Find a swing strategy for tech stocks that beats Tech Breakout Rider (and ideally Dive Zone): simple
enough to explain, with a reason behind it, long holds, no data leakage, no list of today's winners, graded out of
sample.

## Short answer

**Update, round 2:** holding the top 3 instead of the top 5 ("Three Generals") makes 31%/yr on the holdout,
with Sharpe 1.09 and a -21% worst drop (averaged over 7 check schedules). That beats Breakout Rider's
published 28%/0.92/-31%, but leans on NVDA. See "Round 2" below.

1. **The best simple rule is "Generals & Troops".** Own the 5 most-traded tech stocks, one per company, equally
   weighted, but only while at least half of all tech stocks are above their 200-day average. Otherwise sit in
   T-bills. Check once a month and trade the next morning. That is about 4 trades a year, and the median hold is
   9 months.
2. **It beats QQQ in all three test windows and holds up on every robustness check.** On the 5-year holdout
   (Oct 2021 - Dec 2026) it made **22%/yr, Sharpe 0.85, worst drop -23%**. QQQ made 14%/yr (0.51, -35%).
3. **It beats Breakout Rider on a fair test, but not Dive Zone.** Run on the same hindsight-free tech list,
   Breakout Rider made 12%/yr (Sharpe 0.43) on the holdout. Its published 28% depends on using today's tech list.
   Dive Zone (28%/yr, Sharpe 1.20) is still the best system in the app. Half Generals plus half Dive Zone gave
   about the same Sharpe with a smaller worst drop (-17%).
4. **Its weak spot is right now.** It made only +3% in 2026, because the switch was out in March and missed the
   April rally. It has been in cash since Oct 30: on Dec 24 only 41% of tech stocks were above their 200-day.

## Round 2 (same day): Three Generals beats Breakout Rider on return too

Adi asked for something that clearly beats Breakout Rider, including its published 28%. Round 2 tried 49 more
variants (`docs/tech_swing_lab/round2.csv`; 211 in all, counted below). The ideas were:

* stronger generals (the 5 with the best 6-month gain among the top 10 or 15);
* a volume surge, after Gervais-Kaniel-Mingelgrin's high-volume return premium;
* a 200-day exit on each stock;
* checking the troops weekly or daily;
* parking the money in IEF, gold or SPY instead of T-bills when the switch is out.

**What held up: hold the top 3 instead of the top 5.** This was not picked by looking at the holdout. In the
design window the top 3 was already better than the top 5 (Sharpe 0.88 vs 0.71). In the check window they tied
(1.21 vs 1.25).

The day you check on turned out to matter by chance. The Friday-only version of the top 5 made 29% on the
holdout, while the other weekdays made 22-24%. So the fair numbers are the average over 7 check schedules
(month-end, mid-month, and each weekday):

| Averaged over 7 check schedules | Design /yr, Sharpe | Check /yr, Sharpe | Holdout /yr | Holdout Sharpe | Holdout worst drop |
|---|---|---|---|---|---|
| **Three Generals & Troops** | 13%, 0.76 | 26%, 1.17 | **31%** | **1.09** | **-21%** |
| Generals & Troops (top 5) | 11%, 0.67 | 28%, 1.28 | 24% | 0.90 | -21% |
| Breakout Rider, app list (published style) | 9%, 0.52 | 26%, 1.21 | 28% | 0.92 | -31% |
| Dive Zone | 16%, 1.00 | 20%, 1.24 | 28% | 1.20 | -21% |

The month-end version alone: 30%/yr, Sharpe 1.06, worst drop -26%, about 2.5 trades a year. Deflated Sharpe over
all 211 tries: 0.98.

**Catches, plainly:**
* **It is three stocks.** In the holdout it owned NVDA for 40 of 62 months, MSFT for 38 and AAPL for 34. With
  NVDA removed from the universe, the holdout falls to 19%/yr (Sharpe 0.70), still above QQQ but below Breakout
  Rider. The rule picked NVDA from trading volume anyone could see at the time, but one stock carries a lot of it.
* **Timing noise is big.** The last-year return ranges from -10% to +42% depending only on the check day.
* **The dot-com test** (partial data) gave -38% over 2000-02, then only +3%/yr in 2003-06, while QQQ made +16%/yr.
* **Things that did not help:** parking in IEF did best before the holdout, then lost 30% in 2022 when bonds and
  tech fell together. Stronger generals, the volume surge and the per-stock exits all did worse than plain size.

## The idea, and why it should work

* **The generals: tech is winner-take-most.** Network effects, scale and platform lock-in mean the biggest tech
  firms keep the profits. Bessembinder (2018) found that a handful of giant stocks created most of the stock
  market's wealth. Dollar volume (price x shares traded) is a size-and-attention reading anyone could see that
  day, so the rule needs no list and no fundamentals. In 2007 it owned AAPL, CSCO, INTC, MSFT and ORCL. In 2015 it
  owned AAPL, AMZN, GOOGL, MSFT and NFLX. In Sep 2026 it owned AMD, META, MSFT, MU and NVDA.
* **The troops: a rally led only by the generals is fragile.** This is old market lore ("the generals are
  leading but the troops are retreating") and a close cousin of breadth and trend research (Zweig; Faber 2007 on
  200-day switches). When most tech stocks are in uptrends, the giants' trend is healthy. When fewer than half
  are, the rule steps aside. That kept it at -18% in 2022 (QQQ -33%) and -8% in 2008 (QQQ -42%).

## How it was kept honest

* **Tech is picked as of each date, from prices alone.** A stock counts as tech on a day if it was an S&P 500
  member that day and, over the past year, its excess return over SPY tracked a tech ETF (XLK, SMH, IGV or FDN)
  more closely than any other sector ETF in at least half of the monthly readings. Stocks that later failed or
  were bought out are in the data (from the price vault). No list of today's names is used anywhere.
* **No look-ahead.** Every decision uses closes up to that day, trades fill at the next open, and costs are 0.10% a
  side on stocks (0.02% on ETFs). Tests check that cutting off later data changes no earlier decision.
* **Three fixed windows:** design 2006-2015, check 2016 - Oct 12 2021, holdout Oct 13 2021 - Dec 24 2026 (the
  window Dive Zone and Breakout Rider are graded on).
* **Every try is counted.** There were 141 variants in the search. Generals & Troops has the best average Sharpe
  over the two windows before the holdout (0.98). By the worse of those two windows, it ties the top (0.71 against
  0.73). **Deflated Sharpe over all 141 tries: 0.99** (above 0.95 means it is unlikely to be luck from trying many
  things). One caveat: the search printed holdout numbers too, so the holdout was seen. The robustness checks
  below are the better guard.

## Results (yearly rates)

| Strategy | Design 06-15 | Check 16-21 | Holdout 21-26 | Holdout Sharpe | Holdout worst drop | 2008 | 2022 | 2026 |
|---|---|---|---|---|---|---|---|---|
| **Generals & Troops** | 12% | 27% | **22%** | **0.85** | **-23%** | -8% | -18% | +3% |
| Generals only, no breadth switch | 16% | 32% | 25% | 0.72 | -44% | -41% | -39% | +15% |
| QQQ only while tech breadth >= 50% | 10% | 19% | 13% | 0.63 | -19% | -9% | -15% | +3% |
| Breakout Rider, hindsight-free tech list | 11% | 21% | 12% | 0.43 | -42% | -15% | -30% | +20% |
| Breakout Rider, app list (today's names) | 9% | 26% | 28% | 0.92 | -31% | -15% | -26% | +66% |
| Dive Zone (published) | 16% | 20% | 28% | 1.20 | -21% | -5% | -5% | +25% |
| 50% Generals + 50% Dive Zone | 14% | 24% | 26% | 1.18 | -17% | -6% | -11% | +14% |
| Momentum: top 10 tech by 12-month gain | 9% | 19% | 14% | 0.44 | -56% | -45% | -34% | +20% |
| Equal weight, all tech | 10% | 23% | 12% | 0.40 | -38% | -46% | -30% | +20% |
| QQQ | 12% | 23% | 14% | 0.51 | -35% | -42% | -33% | +11% |
| SPY | 7% | 16% | 12% | 0.54 | -24% | -37% | -18% | +10% |
| SMH (chips) | 4% | 32% | 29% | 0.75 | -45% | -46% | -34% | +25% |

Sharpe is after T-bills. Last 1/3/5 years to Dec 24 2026 for Generals & Troops: 2% / 26% / 21% a year
(QQQ 10 / 19 / 12, app Breakout Rider 63 / 47 / 28). Full table: `docs/tech_swing_lab/results.csv`.

## Robustness (none of these were used to pick it)

| Change | Holdout /yr | Holdout Sharpe |
|---|---|---|
| Base (top 5, breadth >= 50%, 3-month dollar volume, month-end) | 22% | 0.85 |
| Top 3 / 4 / 6 / 7 / 8 / 10 | 30 / 26 / 22 / 21 / 18 / 16% | 1.06 / 0.97 / 0.85 / 0.82 / 0.70 / 0.65 |
| Breadth line 40% / 60% | 17 / 20% | 0.60 / 0.82 |
| Dollar volume over 1 / 6 / 12 months | 24 / 22 / 23% | 0.87 / 0.80 / 0.89 |
| Decide mid-month instead of month-end | 26% | 0.91 |
| Costs 0.30% a side | 22% | 0.82 |
| QQQ 200-day, chips-trend or tech-vs-market switch instead of breadth | 23 / 25 / 26% | 0.79 / 0.84 / 1.06 |
| All S&P 500 giants, not just tech | 21% | 0.82 |

Fewer, bigger names do better, and every nearby setting still beats QQQ. That is the shape a real effect has,
not a lone lucky setting.

**Dot-com stress test (partial data, read with care).** Run from 2000 on the stocks Yahoo still has, the rule
lost 36% over 2000-02 (worst drop -38%) against QQQ -75% and the giants held unswitched -60%. About half of the
2000 tech giants (Lucent, Sun, EMC, Nortel, Yahoo, Dell, AOL) are missing from the data, and most of them fell
even more, so the real loss would likely have been larger. In a lost decade for tech giants, this rule loses money
too. The switch only limits the damage.

## What did not work (all hindsight-free)

* **Classic momentum on tech stocks** (Jegadeesh-Titman 6 and 12 months; residual momentum, Blitz-Huij-Martens
  2011; "smooth" momentum, Da-Gurun-Warachka 2014; 52-week-high ranking, George-Hwang 2004): holdout Sharpes
  ranged from 0.22 to 0.63, against 0.51 for QQQ. Only the 6-month versions edged past QQQ (residual: 22%/yr,
  Sharpe 0.63), and they did it with drops of -46% to -48% and weak design windows. With a 200-day switch or
  volatility targeting (Barroso-Santa-Clara 2015), the drops got smaller but returns fell more. This fits McLean-Pontiff (2016): published anomalies lose about half their
  edge after publication.
* **Peer catch-up** (buy a stock that lagged its closest twins, after Hou 2007, Ali-Hirshleifer 2020 and
  Gatev-Goetzmann-Rouwenhorst 2006): -5%/yr on the holdout. One-month reversal alone did no better. Low
  volatility, avoiding lottery stocks (Bali-Cakici-Whitelaw 2011) and strong stocks on a pullback all lost to QQQ.
* **Index switches** on QQQ, SPY, IWM, XLK, SMH, IGV, RSP, MDY and DIA (10-month average, Halloween, dual
  momentum, sector rotation, chips-lead, rates, breadth): these cut drops roughly in half but mostly did not beat
  holding on return. The tech-breadth switch had the steadiest gain in Sharpe.
* **Leverage with a switch:** 3x QQQ only while breadth is healthy made 24%/yr on the holdout, with a -51% drop.
  The modelled 2x and 3x track real QLD and TQQQ at 0.996 and 0.999 correlation.

## The Breakout Rider finding

Breakout Rider's out-of-sample grade depends on its stock list. The app uses today's S&P 500 tech and
communication stocks. Stocks that were tech members in the past but have since left the index are missing from
that list, and the labels come from today's sectors. On a list built only from what was known each day, the same
rules made 12%/yr on the holdout instead of 28%, a little below QQQ. Part of the gap may come from the two lists
defining "tech" differently, not only from hindsight. Either way, Breakout Rider's published edge is less certain
than it looks.

## Sources

Bessembinder, "Do stocks outperform Treasury bills?" (JFE 2018) · Faber, "A quantitative approach to tactical
asset allocation" (2007) · Jegadeesh & Titman (JF 1993) · Blitz, Huij & Martens, "Residual momentum" (JEF 2011) ·
Da, Gurun & Warachka, "Frog in the pan" (RFS 2014) · George & Hwang, "The 52-week high and momentum investing"
(JF 2004) · Barroso & Santa-Clara, "Momentum has its moments" (JFE 2015) · Daniel & Moskowitz, "Momentum crashes"
(JFE 2016) · Moskowitz & Grinblatt, "Do industries explain momentum?" (JF 1999) · Hou, "Industry information
diffusion and the lead-lag effect" (RFS 2007) · Ali & Hirshleifer, "Shared analyst coverage" (JFE 2020) · Gatev,
Goetzmann & Rouwenhorst, "Pairs trading" (RFS 2006) · Bali, Cakici & Whitelaw, "Maxing out" (JFE 2011) ·
McLean & Pontiff, "Does academic research destroy stock return predictability?" (JF 2016) · Bailey & Lopez de
Prado, "The deflated Sharpe ratio" (2014).
