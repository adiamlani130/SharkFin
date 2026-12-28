# Options odds and the fear map

Research page, **Options odds** tab. Code: `sharkfin/implied.py` (math), `sharkfin/implied_ui.py` (tab),
`research/fear_map_build.py` (history). Tests: `tests/test_implied.py`.

## The idea in one breath

An option's price says how much the market expects the stock to swing. Do that for every strike and expiry and you
get the implied-volatility surface. The way call prices bend across strikes is the market's probability curve for
the price on that date (Breeden and Litzenberger, 1978). So the page can say "options imply a 9% chance NVDA is
down 20% or more by March" straight from option prices.

## How it is computed

1. **Quotes.** Yahoo's option chain (Alpaca's free quote feed when Yahoo has none): about ten expiries from a week
   to 18 months. Two-sided quotes only, priced at the bid/ask midpoint, spreads over 60% of the price dropped.
2. **Forward and implied vol.** The forward price comes from put-call parity at the strikes nearest the price
   (F = K + e^(rT)(C - P)), so dividends need no separate input. Each out-of-the-money option (puts below F, calls
   above) is turned into an implied vol with Black's formula.
3. **Smile.** Per expiry, Gatheral's SVI curve is fitted to total variance w(k) = iv² T across k = ln(K/F),
   weighted by tighter spreads. Expiries that fit worse than 8 vol points on average are dropped.
4. **Odds.** On a fine strike grid, P(price at expiry < K) = 1 + dC/dK, where C is the undiscounted call price
   from the fitted smile; the density is d²C/dK². The CDF is forced to rise (clips any small arbitrage patch) and
   to hold all the probability. Tests check that a flat smile gives the lognormal answer and the mean equals the
   forward.
5. **Surface chart.** Total variance is interpolated linearly in time between expiries on a regular grid.

## What it is not

These are risk-neutral odds: what option prices imply, with the price of crash insurance inside them. They are not
a forecast and not a trade signal. American-style early exercise (single stocks) and stale quotes add small errors;
tails beyond the last traded strike are SVI's straight-line wings.

## Fear map

SPY and QQQ surfaces rebuilt for every trading day from Feb 1, 2024 to Dec 24, 2026 from real option trades
(Alpaca/OPRA daily bars; monthly expiries; strikes on $5 steps from 70% to 125% of the price; 7 to 200 days left).
Weekly frames are animated in 3D; daily lines show 1-month at-the-money vol, skew (90% minus 110% strike vol, 1
month) and the curve (1-month minus 3-month vol).

The three biggest fear spikes it finds, on both SPY and QQQ: **Apr 8, 2025** (SPY 1-month vol 40%, QQQ 45%),
**Nov 20, 2026** (30% / 40%, the chip and software selloff) and **Aug 5, 2024** (28% / 36%). In all three the
1-month vol jumped 3 to 8 points above 3-month vol (normally about 1 point below), which is the "front edge shoots
up" shape in the animation.

### Did the odds hold up?

One reading per monthly expiry, the day closest to a month before it (34 expiries, no overlapping outcomes):

| | Implied 5%+ drop | Real | Implied 5%+ gain | Real | Implied 10%+ drop | Real |
|---|---|---|---|---|---|---|
| SPY | 8% | 12% (4 times) | 11% | 15% | 2.6% | 2.9% (once) |
| QQQ | 14% | 12% (4 times) | 20% | 24% | 5.3% | 5.9% (twice) |

Every trading day (overlapping windows, n = 622): SPY drop 8.7% implied vs 11.7% real, gain 11.8% vs 12.2%; QQQ
drop 14.6% vs 14.3%, gain 20.7% vs 21.2%. Over this short, eventful window the odds were in the right ballpark. The
textbook finding (implied crash odds run above real ones over long samples) did not show up for SPY here; 34
months is far too few to say either way.

Rebuild: `python -m research.fear_map_build` (needs ALPACA_API_KEY / ALPACA_SECRET_KEY; about 10 minutes, cached in
`.lab_fear/`).
