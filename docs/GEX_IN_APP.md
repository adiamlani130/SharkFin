# GEX next to the VIX (Dec 27 2026)

**What shipped:** a GEX line in the dashboard's *Market mood* card, plus an expander with the evidence table.
Code: `sharkfin/gex.py`, `data.gex_history()`, `app_pages/home.py`. Check: `research/gex_app_check.py`. Tests: `tests/test_gex.py`.

## Data and timing
- SqueezeMetrics' free `DIX.csv` (https://squeezemetrics.com/monitor/static/DIX.csv): daily S&P 500 close, DIX, and GEX
  (dealers' estimated gamma). It is S&P-wide, daily, published after the close. Cached 3 hours (kept on disk).
- If the file can't be reached (e.g. Streamlit Cloud blocked or the site down), the card says GEX is unavailable and
  everything else shows as before. A reading older than 6 days is flagged.
- A day's GEX and VIX are both known at its close. GEX is ranked against the 252 sessions before it only, then compared
  with the next day's S&P move. Bands: bottom fifth / middle / top fifth. Fixed in advance, read on 2012-2020, checked on 2021-2026.

## Results (S&P 500, May 2012 - Dec 23 2026)

Next-day move by GEX band, as a multiple of the VIX's implied daily move (VIX / sqrt 252):

| GEX band | 2012-20 move vs VIX | 2021-26 move vs VIX | 2012-20 odds of 2%+ drop | 2021-26 odds of 2%+ drop |
|---|---|---|---|---|
| Bottom fifth | 0.79x | 0.72x | 8.1% | 7.1% |
| Middle | 0.59x | 0.62x | 2.2% | 2.7% |
| Top fifth | 0.43x | 0.48x | 0.9% | 0.8% |

The size effect held out of sample.

- **Beyond the VIX?** Modestly. GEX and VIX percentiles correlate -0.65. Out-of-sample R2 of log next-day move size:
  VIX 0.093 -> VIX+GEX 0.101 (high-low range: 0.412 -> 0.442). In the high and low VIX bands, low GEX still meant
  bigger moves and more 2% drops (VIX high: 8.7% vs 7.4% / 0% for mid / high GEX in 2021-26); not in the middle band.
- **Against VIX1D (2023-26)**: almost nothing on size (R2 0.098 -> 0.100), but VIX1D high + GEX low still had 6.3% 2%-drop
  odds vs 0.7% with GEX middle.
- **Direction:** no usable signal. Low-GEX days were followed by slightly higher average returns (t 1.8 over 2012-26)
  with much bigger swings. Earlier labs: GEX as a filter did not help Dive Zone, Breakout Rider or the NQ strategies;
  "fear day long" (VIX high + GEX low) held in the NQ lab but is not in the app; the 0DTE QQQ iron fly's GEX switch
  went -1.9% in its first 28 forward days and stays in paper testing.

## Where it is used
- Dashboard > Market mood: GEX label (Amplified / Normal / Cushioned), GEX-adjusted average move for the next session
  (VIX implied move x the band's historical ratio), and the historical 2% drop odds for today's VIX band x GEX band.
- Not used to pick or filter trades anywhere, because it didn't help there.
