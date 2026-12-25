# Product decisions (Dec 23 2026)

The owner's answers to the 80-question review of how every part of SharkFin works. "Keep" means the current method stays.
Notes in quotes are the owner's own words, condensed.

## Data and platform
- Prices: Yahoo live; a nightly saved copy only where it saves calls or compute.
- Company figures: Yahoo first, SEC filings fill gaps or replace where better; label each number's source.
- Caching: memory + disk, plus heavy shared results (scans, backtests, forecast models) in Supabase. Stay live, no precompute-only.
- Platform: Streamlit for now; a web-app rewrite is being considered later.
- Keep: refresh on load/click, fja05680 members, Yahoo delisted prices with the bias noted, 10-year (valuation) / T-bill (backtests).
- Accounts: Supabase + Google sign-in. The Welcome page becomes the sign-in page, with a creator (owner) login.

## Market Dashboard
- Today card: keep everything, add futures, pre-market and VIX.
- Sectors: keep. Watchlist: add signals and next earnings date.
- Headlines: top market headlines plus big news on holdings ("if there's any crazy ones for the ones I hold").

## Top Performers
- Keep universe, six safety rules, equal V/Q/M, sector comparison, top 25.
- Value: keep five yields, but test which ones matter ("I think these are overrated").
- Quality: ROIC + margin stability. Momentum: 3/6/12-month blend plus a risk-adjusted part.
- Track each month's list vs SPY going forward. Does it work?: one short card.

## Research (was Research and Valuation)
- Dec 2026: fair value scrapped (DCF, excess-return model, peer-implied prices, 40/40/20 blend, verdict). Adi: not
  right or realistic. The 12-month target is now the analysts' average target (bear/bull = lowest/highest target);
  the buy range, peer multiples (as a comparison table only) and health checks stay.
- News tone: word list; Claude only if close to free.
- AI note: Sonnet by default, Opus on request.

## Forecasts
- Keep the models, the bands and the timeframes and wording.
- Earnings move: test options-implied vs the stock's own report days; owner leans to options.
- Drift: keep only if it keeps working.
- Catalysts: FDA and trial results for biotech, and equivalents in other industries (launches, product events, patents), after
  researching what actually moves prices.
- Show a live record of past forecasts vs what happened.

## Strategy Playbook and backtesting
- Keep Dive Zone + Breakout Rider. Mix: test every weighting and pick the best, recent 3 years weighted more ("bullish on
  tech/AI, fine with more volatility").
- Settings frozen, with a yearly health check. Keep Breakout Rider's universe, idle cash in SPY, Oct 2021+ headline stats.
- Keep next-open fills, 5 bps, Sharpe-averaged tuning, equal slots, daily bars.
- Add a random-reshuffle significance test to walk-forward. Benchmarks: SPY, QQQ, equal-weight S&P.
- Strategies should be less active, more passive ("no one should have to be near day trading").

## Strategy Lab, News, Radar, Portfolio, Alerts
- Lab: plain English to rules with AI; basket first, then single stock; luck test; own signals in alerts and on the Dashboard.
- News: add SEC 8-K filings and other big news; keep ranking; catalysts tab drops what doesn't matter (congressional trades dropped, Dec 24).
- Radar: let the owner add themes; keep stages and page.
- Portfolio: keep HRP and manual/CSV; add stress tests and exposure warnings, remove metrics that add little.
- Alerts: ntfy, once a day (one time slot, not two); cover signals, exits, threat level, earnings reminders, Shark list changes.

## Design and process
- Keep the pink theme, sidebar groups, desktop-first. Numbers first, explanations on hover.
- Keep the old-data / later-years rule and merge-to-deploy. Tests on every PR plus a light nightly data check.
- Move unused research code to a research folder.
