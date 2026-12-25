# Do Merton and Black-Scholes help with anything real?

*December 25, 2026. Research only: nothing in the app changed. Code: `research/merton_bs_check.py`.*

## Short answer

- **Merton is not in the live app today.** It only ever powered the experimental Frontier Lab page (the vol surface, jump radar and jump-gate scoreboard). That page was removed in PR #32. `research/jump_lab.py` and `research/frontier.py` are still in the repo, but no app page imports them.
- **Merton does one thing better than Black-Scholes: it explains why crash puts cost what they cost.** On real SPY prices, 5% out-of-the-money puts traded at **5.2x** their Black-Scholes value (using recent realised vol) but only **1.5x** their Merton value. That is real and worth knowing, but **it did not turn into a trading edge anywhere I tested.**
- **Black-Scholes earns a small, practical place:** buying **8-month calls instead of shares on Breakout Rider signals**. On 73 real trades (it was 17 last time), calls averaged **+55% a trade vs +12% for the same trades in shares**. Most of the gain came from a few big winners, and it is leverage, not free money. Black-Scholes is the tool for showing the cost, breakeven and worst case. Merton prices these calls within 0.2% of Black-Scholes, so it adds nothing here.

## 1. The Merton "jump-share gate", graded on data it never saw

The rule: hold only when the share of SPY's variance that comes from jumps is above its 1-year average. It was frozen on Nov 16. In November it doubled Sharpe from 2021 to 2026, but it was found by looking at that same window. So I graded it on data it had never seen. Next to it I ran two simpler versions: a "model-free" jump share (how much of two years' variance came from the biggest 5% of days) and the plain 200-day moving-average rule.

| Window (Sharpe on excess return, worst drop) | Hold | Merton gate | Model-free gate | 200-day rule |
| --- | --- | --- | --- | --- |
| S&P 500, 1960-2005 (never looked at) | 0.68, -47% | **0.80, -33%** | 0.80, -27% | **0.85, -22%** |
| SPY, 2006 - Oct 2021 | 0.54, -55% | 0.51, -37% | 0.33, -51% | 0.65, -21% |
| 15 other stock ETFs, 2006 - Oct 2021 (average) | 0.44, -57% | 0.45, -39% | 0.29, -52% | 0.47, -32% |
| Dive Zone, 2006 - Oct 2021 | 1.09 | 0.88 | 0.86 | 0.95 |
| Forward, Nov 16 - Dec 24 2026 | | stayed fully invested every day, so no information yet | | |

- From 1960 to 2005 the gate is not luck. Shifting it to random other dates beat it only 0.7% of the time. **But a model-free version did just as well, and the 200-day line did better**, so Merton itself adds nothing.
- It **hurt Dive Zone and Breakout Rider** before 2021, and it gives up a lot of return: SPY's 2006-21 gain fell from +369% to +264%.
- Verdict: the gate is a mediocre risk-off switch that doesn't need Merton. It should not go into the Playbook.

## 2. Is Merton's "fair volatility" a better risk forecast?

I forecast the next month's S&P volatility walk-forward, 2000-2026, and measured out-of-sample R² (higher is better).

| Inputs | R² |
| --- | --- |
| VIX alone | **0.55** |
| VIX + recent realised vol | 0.55 |
| VIX + recent realised + Merton fair vol + jump share | 0.55 |
| Merton fair vol alone | 0.11 |
| Plain 2-year realised vol (same data Merton sees) | 0.11 |

Merton's fair vol is just two-year realised vol with extra steps. VIX already contains everything it knows.

## 3. Timing option selling with the volatility premium

The test sold a one-month at-the-money S&P straddle every month from 1992 to 2026. Prices were modelled with Black-Scholes at 0.9x VIX. Each timing rule traded only when its signal was above its running median.

| Rule | Sharpe | Worst month |
| --- | --- | --- |
| Every month | **0.90** | -15% |
| Only when VIX minus realised vol is high (Black-Scholes premium) | 0.74 | -12% |
| Only when VIX minus Merton fair vol is high (Merton premium) | 0.48 | -12% |

Neither timing rule beat simply selling every month, and the Merton version was the worst.

## 4. Real SPY option prices (Alpaca, Feb 2024 - Dec 2026)

The test sold a ~30-day SPY put every week and held it to expiry. Returns are on the cash set aside to cover the strike, after a 1.5% spread cost.

| Put | Trades | Avg a trade | Win rate | Worst | Market / Black-Scholes | Market / Merton |
| --- | --- | --- | --- | --- | --- | --- |
| 5% out of the money | 123 | +0.35% | 94% | -5.3% | 5.2x | 1.5x |
| At the money | 140 | +0.43% | 79% | -10.3% | 1.2x | 0.9x |

- Selling only when the put looked rich against Merton did a bit better (+0.43% vs +0.23% on skipped weeks for the 5% put). That difference is about 0.6 standard errors and reversed in 2025, so it's noise. Using Black-Scholes as the yardstick did worse.
- The put selling itself made money in a mostly rising market. That's ordinary short volatility, with real crash risk.

## 5. Breakout Rider with real 8-month calls

The test covered every Breakout trade bought since Feb 2024 that had real trades in an ~8-month at-the-money call on the buy day: 73 of 87. Each call was bought at that day's volume-weighted price and sold at the last trade on or before the sell day. One trade with a possible split was dropped.

| | Calls | Shares (same trades) |
| --- | --- | --- |
| Average a trade | **+54.5%** | +12.2% |
| Median a trade | -15% | -1% |
| Win rate | 42% | 49% |
| 2024 / 2025 / 2026 average | +38% / +92% / +29% | +12% / +20% / +4% |
| Without the 3 best trades | +26% | +6% |
| At a 3% spread instead of 1.5% | +51% | |
| Call using 25% / 50% of the slot's money | +13.6% / +27.3% | +12.2% |

- Real prices sat close to both models (market price / Black-Scholes = 0.91, market price / Merton = 0.95). For long-dated at-the-money calls, the two models are basically the same.
- Calls won in each of the three years. At 25% of the slot they roughly match shares, but the loss is capped at the premium. At 50% they make more but swing harder. These are only 2024-26 trades, and that span had a strong run in chips.

### Where the two models actually differ (same total vol, SPY's latest fit)

| Option | Merton vs Black-Scholes |
| --- | --- |
| 8-month at-the-money call | -0.2% |
| 1-month at-the-money put | -2% |
| 1-month 5% out-of-the-money put | +7% |
| 1-month 10% out-of-the-money put | +74% |
| Same-day 1.5% out-of-the-money put | +102% |

Merton only matters for short-dated, far out-of-the-money options. None of SharkFin's strategies trades those profitably.

## Where they belong in the app

1. **Black-Scholes: a small "trade it with calls" card on Breakout Rider signals.** For each live signal it would show the real ~8-month at-the-money call: premium, breakeven, implied vol, and what it pays if the stock does what past Breakout winners did. It would carry a plain warning that most calls lose and the average comes from a few winners. This is the one place the evidence supports.
2. **Merton: no place in the product.** Its gate is beaten by a 200-day line. Its fair vol is beaten by VIX. Its edge in pricing crash puts only matters when you have no market quotes, and the app has them. It's still a good interview story: "I tested a jump-diffusion model against Black-Scholes on 66 years of S&P data and real option prices. It explained the option skew far better but added no trading edge, so I left it out."

## Run it

```
python -m research.merton_bs_check gate      # also writes the placebo test
python -m research.merton_bs_check volfc
python -m research.merton_bs_check shortvol
python -m research.merton_bs_check realputs  # needs ALPACA_API_KEY / ALPACA_SECRET_KEY
python -m research.merton_bs_check breakout  # needs Alpaca keys
python -m research.merton_bs_check gap
```

The data cache is `.lab6/` (gitignored). Results tables are in `.lab6/out/` and the project files folder `merton-bs-check/results/`.

---

# Part 2: finding Merton a place outside the strategies

Adi asked for creative uses that leave the strategies alone. I tested three ideas, then built the ones that held up. Code: `research/merton_uses.py`. App code: `sharkfin/jumps.py` and `sharkfin/options.py`.

## A. Tail-risk meter: does Merton predict bad days better than a bell curve?

Each week, the test used the trailing two years to predict the chance of a day worse than -3% and a month worse than -10%. It made three predictions: a bell curve (the Black-Scholes assumption), Merton, and plain counting of past bad days. Each was graded on what happened next.

| Day worse than -3% | Actual | Bell curve | Merton | Counting |
| --- | --- | --- | --- | --- |
| 50 big stocks, 2002-2026 | 4.9% of days | 6.6% | **5.0%** | 5.1% |
| S&P 500, 1962-2026 | 0.76% | 0.63% | 0.84% | 0.75% |

Merton is much better calibrated than the bell curve on bad days, but no better than simply counting. For -10% months, all three over-predicted on stocks, and counting was closest. **Verdict: it fixes the bell curve's blind spot, but it isn't magic.**

## B. Stock "shock profile": forecasting next year's -5% days

Each quarter, for 50 large stocks from 2006 to 2026, the test forecast the next year's number of days worse than -5%, using the trailing two years.

| Forecast | Average miss (days) | Rank correlation with what happened |
| --- | --- | --- |
| Bell curve | 4.2 | 0.44 |
| Counting the last two years | 3.6 | 0.40 |
| **Merton** | **3.4** | **0.44** |

Merton missed by the least in both halves (2004-14 and 2015-26). The bell curve was badly off in both directions: it over-predicted before 2015 and under-predicted after. **This is the one place Merton is the best tool we tested.**

## C. Market mood and confluence

The mood measure is options-implied volatility (VIX1D for today, VIX9D for the week, VIX for the month) divided by Merton's fair volatility from two years of S&P history.

- As a predictor of S&P returns from 1992 to 2026, it was weaker than the plain VIX z-score at every horizon.
- As a confluence label on Dive Zone and Breakout Rider entries (fearful vs calm markets), the gaps flipped sign between 2006-16 and 2017-26. It's noise.
- **Verdict: a nice way to describe the mood, with no edge.** The app shows it as context and says so.

## What's in the app now (display only, no strategy changes)

1. **Research → Overview → "Shock profile"** (Merton): expected -5% and -10% days a year, the chance of a -10% month, a fat-tail factor (Merton vs bell curve), and how much of the stock's volatility comes from jumps. Hover text gives the test result above.
2. **Market Dashboard → "Market mood"** (Merton plus options): Today / This week / This month, each rated Calm, Normal, Nervous or Fearful. The cut-offs are each index's own quartiles and top tenth against Merton fair vol. Each also shows the typical move options price in and history's odds of a big drop. The help text says it's descriptive only.
3. **Strategy Playbook → Tech Breakout Rider → today's signals → "Trade these with calls instead (optional)"** (Black-Scholes): a toggle loads the ~8-month at-the-money call for each signal, showing cost per contract, implied vol, breakeven move, what the call does if the stock is up 20%, flat, or down 10% after 3 months, and the bid/ask spread. It sits next to the 73-trade real-price result. It only appears on days with signals. The tech switch was off on Dec 24, so it isn't in the screenshots.
