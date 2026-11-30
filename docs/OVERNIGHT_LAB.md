# 23-Hour Trading: Where the Edges Are (and Where They Aren't)

SharkFin research, Nov 30 2026. Research only, nothing here is wired into the app.
Code: `sharkfin/overnight_lab.py` and `sharkfin/overnight_data.py` (run `python -m sharkfin.overnight_data`, then
`python -m sharkfin.overnight_lab`). Result tables: `/mnt/project-files/overnight-trading/results/` (rebuilt into `.lab5/results/` by the lab).

---

## The short version

1. **The overnight session is where US stocks have made their money, and most of it happens between about 7 pm and 4 am New York time.** That is exactly the window the new exchange night sessions open. On QQQ, the 7 pm to 4 am window gained about 3.6 to 5.1 bps a night in both 2016-20 and 2021-26. The 4 pm to 7 pm and 4 am to 9:30 am stretches were close to zero. The regular day was small.
2. **Holding only that window is a calm sleeve, not a growth engine.** QQQ held 7 pm to 4 am, after costs: 9% a year with a 7% worst drop in 2021-26 (Sharpe 1.13), against 14% a year and a 35% drop for buy and hold. But in 2016-20 it was worse than buy and hold on risk too (Sharpe 0.58 vs 1.11). And on Blue Ocean itself (the venue brokers route to today), crossing the spread ate almost all of it for SPY and QQQ.
3. **The one real speed edge: earnings after the bell.** When a large-cap report moves the stock 4% or more in the first after-hours hour (4 to 5 pm), trading in the same direction at 5 pm and getting out at the next 9:30 open made **+88 bps a trade after 20 bps of costs** (263 reports, t = 3.4, positive in 2024 and in 2025-26). It is mostly on the downside: after big drops, the stock kept falling another 1.4% by the open on average. **By 6 pm most of it was gone, and by 8 pm all of it.** The 23-hour session does not create this edge. It just gives more hours to act on it.
4. **Headlines outside market hours did not keep moving large caps** (13,290 headlines, Apr-Nov 2026), and that includes the 41 patent and IP headlines. Large caps react a little (about 0.3 to 0.6% on average) and the reaction does not continue after costs. A patent edge, if there is one, is in small single-product companies, which also have the worst overnight spreads.
5. **Costs at night are real.** Real Blue Ocean quotes: SPY and QQQ about 1.5 to 1.8 bps (5 to 8 times the daytime spread). Mega-caps 3 to 8 bps. Mid-caps and meme names 20 to 400 bps (ROKU about 250, DKNG about 100, ARKK about 90). Top-of-book size is only about 250 to 300 shares.
6. **Things that did not work:** futures leading stocks overnight (no edge after the spread), fading or following the Sunday-night gap, weekend nights (they earn *less* per night than weekday nights), and harvesting S&P 500 "overnight winners" (the pattern persists but daily round trips eat it).
7. **There is no patent tracker in the SharkFin repo yet.** I checked every branch. The closest pieces are the SEC 8-K biotech catalyst lab, the News page's catalyst desk, and the "big non-earnings news day" study. Section 5 says what a patent and overnight-news desk would need and how to test it honestly.

If you want to "capitalize heavily", the plays worth real money, in order, are: **(A)** the after-hours earnings rule, **(B)** using the night session to *protect* what you already hold, and **(C)** a small night-window sleeve on QQQ or SPY using limit orders. Everything else is noise or costs.

---

## 1. What actually changes on Sunday Dec 6

From the exchange filings and law-firm notes (sources at the end). The details are still moving this week.

| Item | What we know (as of Nov 29-30 2026) |
|---|---|
| Start | **Nasdaq** night session scheduled to start **Sunday Dec 6, 9:00 pm ET** (first trades carry a Monday Dec 7 trade date). **NYSE Arca** (not the NYSE itself) adds an overnight session the same night. **Cboe EDGX** says "expected" Dec 6, depending on SIP, DTCC and corporate-action readiness. **24X** and **MEMX** are also approved. |
| Hours | Nasdaq: one **Day Session 4:00 am-8:00 pm** and a **Night Session 9:00 pm-4:00 am**, Sunday 9 pm to Friday 8 pm. **Closed 8-9 pm** every weekday. |
| Readiness | As of Nov 29, Nasdaq still owed the SEC a final readiness filing, the SIP's last rehearsal is the night of Dec 4, and **no big broker had announced routing to the exchange night sessions**. Treat Dec 6 as likely but not certain. |
| Orders | **Limit orders only** in practice. No opening or closing auctions overnight (no MOO, LOO, MOC, LOC). No pegged orders. **Orders still open at 4:00 am are cancelled**, not carried into the morning. **Stop orders are not mentioned anywhere; assume you cannot rely on them.** |
| Price protection | Static **20% "Overnight Price Bands"** around the prior session's price. No regular LULD pauses overnight. Clearly-erroneous rules apply. |
| Halts | If the listing market halts a stock, the night session halts it too. Corporate actions can mean a halt through 8 am. |
| Settlement | Normal T+1. Trades 9 pm to midnight get the **next** day's trade date. |
| Who can trade | Only exchange member brokers. You still go through your broker, whose routing (exchange vs. Blue Ocean, Moon, Bruce or 24X ATS) you don't control. |
| Brokers today (ATS routes) | Interactive Brokers: 10,000+ stocks and ETFs, 8 pm Sun to 3:50 am Fri. Schwab thinkorswim: about 1,100 (S&P 500, Nasdaq-100, Dow, ETFs). Robinhood 24 Hour Market: about 900, whole-share limit orders. Webull and Moomoo: limit only (Moomoo bars shorting overnight). Fidelity: none. |
| Volume | Overnight is still **under 1%** of US stock volume. Most of it happens in the 8-9 pm hour (SEC roundtable panelists). |

**The scar to remember:** on **Aug 5 2024** (the yen carry crash), Blue Ocean, the biggest overnight venue, **cancelled every trade from 1:45 to 3:06 am**, halted, and came back two nights later with about 35 symbols. People who bought the dip that night had their fills erased. Overnight fills are less certain than day fills, and the new exchange sessions have never been tested in a real panic.

---

## 2. Data and the honesty rules

- **Daily prices (Yahoo, 1993-2026):** 14 ETFs, 10 mega-caps, VIX. Adjusted, so dividends show up in the night return.
- **Hourly extended-hours bars (Alpaca SIP, 4 am-8 pm):** SPY, QQQ, IWM, TQQQ, AAPL, NVDA, TSLA from 2016, and 84 more symbols from 2024. Official opens and closes come from Alpaca's regular-hours daily bars.
- **Hourly overnight bars and real quotes from Blue Ocean (Alpaca "BOATS" feed), Sep 2024-Nov 2026.** This is *real* overnight trading, not a futures proxy. Spreads were sampled from 12 random Tue-Thu sessions (Mar 2025-Nov 2026) at ten clock times.
- **NQ and ES futures, hourly (Yahoo, Jul 2024-Nov 2026).**
- **821 earnings reports** (77 large caps, Feb 2024-Nov 2026) from the earlier options lab, with release times.
- **13,290 single-stock headlines stamped outside 9:30-4:00** (Alpaca news, Apr 29-Nov 28 2026. That is all the history this account's feed has). Its timestamps cluster at :01 and :31, so the feed lags the real news by up to about 30 minutes.
- **S&P 500 members since 2008** (daily, Yahoo) for the cross-section test.

Rules, the same as the earlier labs:

- Every rule decides on information it had at the time and **fills at a later price**. Hourly signals fill at the *next* bar's first trade. Daily signals decided at the close fill at the next session.
- Rules were picked on an early window and graded on a later one where possible (2006-15 vs 2016-26 daily, 2016-20 vs 2021-26 hourly, 2024 vs 2025-26 earnings). Both windows are reported.
- Costs are in every number, using the spreads I measured.
- Tests in `tests/test_overnight_lab.py` check that changing prices after a cut date does not change earlier results, and that the night segments add up exactly.

Limits: 2.3 years of real overnight data. The earnings universe is 77 popular large caps (picked in an earlier lab, so tilted toward winners). The news feed is short and late. The S&P cross-section is missing most delisted stocks.

---

## 3. Results

### 3.1 Nights carry the market (daily, 1993-2026)

| | Night (close to open) | Day (open to close) | Hold |
|---|---|---|---|
| SPY, 2016-26, gross bps a session | +4.0 | +1.9 | +5.9 |
| QQQ, 2016-26, gross bps a session | +5.1 | +2.6 | +7.7 |
| S&P 500 members, 2016-26, % a year | **+10.6%** | +3.2% | |
| S&P 500 members, 2008-15, % a year | +4.9% | +6.8% | |

The night share of returns is well known, and it held up here. But **holding only the nights loses to buy and hold for the index ETFs** once you pay even 1 bp a side for the daily round trip (SPY 2016-26: 4.5% a year nights-only vs 14.2% held, Sharpe 0.44 vs 0.84). Single stocks like NVDA, AMD and AVGO had higher Sharpe at night than held, but those are hindsight winners.

**Weekend nights (Friday close to Monday open) earned less, not more, per night** than weekday nights (SPY 2016-26: +2.7 bps vs +4.7 bps), even though they cover three days. Long weekends were negative. Weekend risk has not been paid.

### 3.2 Where inside the night the money is made (hourly, 2016-2026)

Average move per session in bps, using hourly volume-weighted prices (VWAPs). Bold is the 7 pm to 4 am window, the one the new night sessions cover.

| QQQ | 4-5 pm | 5-7 pm | **7 pm-4 am** | 4-8 am | 8-9:30 am | Day |
|---|---|---|---|---|---|---|
| 2016-20 | +0.1 | +1.4 | **+3.6** (t 1.8) | +1.1 | +0.7 | +1.8 |
| 2021-26 | +0.1 | +1.0 | **+5.1** (t 3.4) | -0.7 | +0.2 | +1.6 |

| 7 pm-4 am, bps a night | SPY | QQQ | IWM | TQQQ | NVDA | TSLA | AAPL |
|---|---|---|---|---|---|---|---|
| 2016-20 | 2.9 | 3.6 | 1.8 | 12.4 | 11.7 | 15.2 | 6.5 |
| 2021-26 | 3.8 | 5.1 | 4.7 | 12.1 | 14.7 | 21.9 | 0.9 |

The window when the US is shut (Asia and Europe hours) carries the overnight drift in both halves of the decade, for all seven symbols. The old after-hours (4-8 pm) and pre-market (4-9:30 am) sessions add almost nothing. The NQ futures, hour by hour, show no single "magic hour" (no hour's average return was significant over 2.4 years). The drift is spread across the night.

### 3.3 Can you harvest it?

**Using extended-hours prices (buy across the 7 pm hour, sell across the 4 am hour, measured spread paid):**

| | CAGR 2016-20 | CAGR 2021-26 | Sharpe 16-20 | Sharpe 21-26 | Worst drop 21-26 |
|---|---|---|---|---|---|
| QQQ night window | 5% | 9% | 0.58 | **1.13** | -7% |
| QQQ buy & hold | 25% | 14% | 1.11 | 0.68 | -35% |
| SPY night window | 4% | 7% | 0.54 | **1.12** | -7% |
| SPY buy & hold | 15% | 13% | 0.87 | 0.83 | -24% |
| TQQQ night window | 15% | 21% | 0.69 | 0.92 | -21% |
| TQQQ buy & hold | 59% | 15% | 1.05 | 0.54 | -82% |

**On Blue Ocean itself (Sep 2024-Nov 2026, 8 pm-hour VWAP to 3 am-hour VWAP):**

| | SPY | QQQ | IWM | TQQQ | NVDA | TSLA | AAPL | AMD |
|---|---|---|---|---|---|---|---|---|
| Gross bps a night | 2.0 | 2.4 | 2.9 | 7.4 | 8.9 | 4.3 | -0.2 | 6.0 |
| Spread (one crossing in, one out) | 1.7 | 1.6 | 3.5 | 4.3 | 4.4 | 4.5 | 7.5 | 16.8 |
| **Net** | **+0.3** | **+0.8** | -0.6 | +3.1 | +4.5 | -0.2 | -7.8 | -10.8 |
| Median night $ volume | $40M | $70M | $6M | $57M | $93M | $102M | $11M | $19M |

So the drift is real, but **after paying the overnight spread on today's venue, the index ETFs keep almost nothing.** About half of the 7 pm-4 am drift falls in the 7-8 pm and 3-4 am edges, outside Blue Ocean's hours. What would make this work:

- **Earn the spread instead of paying it:** rest a bid around 8-9 pm and an offer before 4 am. That brings fill risk, and you get filled most when you least want to (adverse selection).
- **Tighter exchange spreads after Dec 6.** That is the real unknown, and worth re-measuring in January with the same code.

Bottom line: **a calm sleeve for idle cash, not a replacement for buy and hold.** It was worse than holding in 2016-20.

### 3.4 What a night costs: real quoted spreads (bps of price, median)

| | 10 am | 3:54 pm | 5 pm | 7:30 pm | 10 pm (BO) | 1 am (BO) | 3:30 am (BO) | 4:30 am | 8 am |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 0.4 | 0.2 | 1.7 | 0.8 | 1.4 | 1.8 | 1.6 | 0.8 | 0.8 |
| QQQ | 0.6 | 0.3 | 2.0 | 1.0 | 1.4 | 1.8 | 1.6 | 1.0 | 1.0 |
| TQQQ | 1.6 | 1.6 | 4.3 | 2.4 | 4.3 | 4.3 | 4.3 | 2.1 | 2.2 |
| NVDA | 0.9 | 0.8 | 2.2 | 2.0 | 3.2 | 6.7 | 5.0 | 3.8 | 2.9 |
| TSLA | 2.5 | 1.9 | 4.0 | 2.6 | 3.5 | 5.7 | 4.1 | 7.9 | 4.7 |
| AAPL | 1.5 | 0.8 | 3.4 | 5.5 | 7.4 | 8.3 | 7.7 | 6.4 | 7.6 |
| AMD | 3.5 | 1.4 | 7.3 | 5.9 | 11.8 | 16.8 | 19.4 | 16.6 | 10.9 |
| PLTR | 2.9 | 1.3 | 5.7 | 7.2 | 7.6 | 10.5 | 8.7 | 11.9 | 11.5 |
| SMCI | 4.7 | 2.9 | 12.7 | 12.1 | 19.3 | 26.6 | 21.4 | 21.8 | 19.2 |
| COIN | 12.1 | 5.3 | 19.2 | 18.9 | 23.8 | 24.1 | 19.8 | 21.1 | 23.9 |
| ARKK | 2.1 | 1.4 | 33.5 | 27.3 | 86.8 | 63.1 | 89.6 | 93.5 | 53.0 |
| DKNG | 6.1 | 2.9 | 68.1 | 73.0 | 115 | 81.0 | 97.9 | 112 | 86.3 |
| ROKU | 24.6 | 4.9 | 22.7 | 79.2 | 249 | 169 | 291 | 243 | 108 |

BO = Blue Ocean. The others are consolidated (SIP) quotes. The median top-of-book size on Blue Ocean was about 250 to 300 shares, so roughly $150-180K for SPY and much less for most names.

### 3.5 Weak-close nights (the app's TQQQ night leg)

Buying when the day closes in the bottom 20% of its range (IBS < 0.2) and selling at the next open held up out of sample:

| Avg bps a night | 2006-15 (pick) | 2016-26 (test) |
|---|---|---|
| QQQ weak close | 7.5 | 15.6 |
| TQQQ weak close | 32.1 | 38.2 |
| SPY weak close | 6.8 | 9.7 |

Selling at 4 am instead of the 9:30 open made **less** (TQQQ 2021-26: +19 bps vs +33 bps a trade) for only a little less risk. **Keep the app's night leg exactly as it is.** The night session does not improve it.

### 3.6 Earnings after the bell: the first hour keeps going

After-close reports by the 77 large caps, Feb 2024-Nov 2026. The signal is the 4-5 pm move. Trades go in the direction of that move, enter at the first trade after the signal hour, and are net of **20 bps round trip**.

| Enter at | Exit | Subset | Reports | Avg net bps | t | Win rate |
|---|---|---|---|---|---|---|
| **5:00 pm** | next open | first-hour move ≥ 4% | 263 | **+88** | 3.4 | 61% |
| 5:00 pm | next open | ... only drops | 133 | **+140** (short) | 4.0 | 64% |
| 5:00 pm | next open | ... only pops | 130 | +36 | 0.9 | 58% |
| 5:00 pm | next open | ≥ 4%, 2024 only | 86 | +72 | 1.7 | |
| 5:00 pm | next open | ≥ 4%, 2025-26 only | 177 | +96 | 3.0 | |
| 5:00 pm | next close | first-hour move ≥ 4% | 263 | +93 | 2.5 | |
| 6:00 pm | next open | first-hour move ≥ 4% | 262 | +25 | 1.1 | |
| 8:00 pm | next open | first-hour move ≥ 4% | 263 | +8 | 0.4 | |
| 9 pm (Blue Ocean) | next open | first-hour move ≥ 4% | 190 | +15 | 0.7 | |
| 3 am (Blue Ocean) | next open | first-hour move ≥ 4% | 190 | -13 | -0.6 | |
| Next open | next close | first-hour move ≥ 4% | 263 | -14 | -0.6 | |

Reading it:

- **The edge lasts about an hour.** Big after-hours moves on earnings keep going from 5 pm into the next morning, especially drops (67% of big drops kept falling). By 6 pm most of the edge is priced, and by 8 pm all of it. Nothing is left for the 9 pm-4 am session.
- **Before-open reports showed the same shape** (+93 bps entering one hour after the release, 81 reports, t = 1.8) but the sample is small.
- About **94 qualifying reports a year** across these 77 names. The median first-hour move was 7.7%.
- Worst single result for a short after a drop: the stock was 8% higher by the open. Size for that.

### 3.7 News outside market hours, including patents (Apr-Nov 2026)

13,290 single-stock headlines on the same ~90 large caps, stamped outside 9:30-4:00. The trade follows the reaction from the first bar after the headline to the next close, minus 20 bps.

| Topic | When | Headlines | Avg reaction | Follow-through to next close (net) |
|---|---|---|---|---|
| Analyst rating | 4-8 pm / 4-9:30 am | 2,554 | 0.63% | -22 bps (t -4.9) |
| Guidance / earnings | 4-8 pm / 4-9:30 am | 814 | 1.29% | -22 bps |
| Contract / partnership | 4-8 pm / 4-9:30 am | 737 | 0.51% | -24 bps |
| FDA / trial | 8 pm-4 am / weekend | 64 | 0.30% | -62 bps |
| Legal / regulatory | 8 pm-4 am / weekend | 91 | 0.35% | -56 bps |
| **Patent / IP** | all hours | **41** | **0.3-0.6%** | no follow-through (+20 / -101 bps, t < 1.5) |

**For large caps, news outside hours is priced by the time a normal feed shows it, and chasing it loses about the cost of the trade.** Patent headlines on Apple, Pfizer, Qualcomm, Disney and the like barely move the stock (Apple's $5.7B Taction jury verdict, Sunday Sep 27: -0.55% by Monday's close). The few outsized patent reactions in this feed were on the *small* party (Netlist naming Supermicro, CMTX vs. Lam). That points to where a patent edge could live, and it is exactly where overnight spreads are 20-400 bps.

### 3.8 Futures leading stocks overnight

Every hour from Sep 2024: does the gap between the NQ futures' last-hour move and the stock's own move predict the stock's next hour? (Enter at the next bar's open.)

- **ETFs (SPY, QQQ, IWM, TQQQ): no.** They track the futures within the hour. Any lag is seconds long and belongs to high-frequency firms.
- **Single stocks at night:** a small catch-up in the most stretched 10% of hours (TSLA +8 bps t 2.1, MU +8, AMD +6). That is less than or about equal to the overnight spread (TSLA 4.5, AMD 17). **No retail edge.**
- **In the 4-8 pm and 4-9:30 am sessions,** stocks that moved away from the futures tended to *snap back* the next hour (SMCI -23 bps, AMD -18, AVGO -12, t about -2 to -3). That is a hint of overreaction worth watching, but it comes from many tries, and the spreads in those hours (12-20 bps on those names) eat most of it.

### 3.9 Sunday night (the weekend gap)

With the futures open since 6 pm, by Blue Ocean's 8 pm Sunday open the weekend news is mostly priced. The Sunday-8 pm gap carried on slightly into Monday's open (+14 bps for 1%+ gaps) but was **not significant** once you count weekends rather than symbols (102 weekends, t 0.8). By Monday's close it was gone. No edge, and Sunday night is the thinnest session.

### 3.10 S&P 500 "overnight winners" keep winning overnight

Rank S&P 500 members each month by last month's average overnight return:

| | Top tenth, nights | Top tenth, days | Bottom tenth, nights | All, nights |
|---|---|---|---|---|
| 2008-15, % a year | **+25.3%** | -10.1% | -2.0% | +4.9% |
| 2016-26, % a year | **+14.9%** | -2.7% | +9.3% | +10.6% |

The pattern persists (the "tug of war": overnight winners keep winning overnight and give it back in the day). But it shrank a lot after 2015. The top tenth's extra night return in 2016-26 is about **1.7 bps a night over the average stock**, which is less than a single stock's overnight round trip. Interesting, not tradeable for us.

### 3.11 Leveraged ETFs at night

- TQQQ 2016-26 nights earned about 13-15 bps each. Holding TQQQ only at night (close to open, 2 bps a side) made 16% a year with a **-72%** worst drop, worse than simply holding it. Leverage at night still carries the crash risk (Aug 5 2024 was a night event).
- The useful leveraged-ETF night trades are **TQQQ weak-close nights** (14% a year, in the market 18% of nights, -37% worst drop, 2016-26) and the TQQQ night window from 3.3 (21% a year, -21% drop in 2021-26, but only 15% in 2016-20).
- SQQQ lost at night like it does in the day. Shorting through inverse ETFs overnight just bleeds.

---

## 4. The playbook

Sizes assume a portfolio running SharkFin's strategies. "Heavily" here means sizing up where there is evidence, not adding trades that have none.

### A. After-hours earnings continuation (the best edge found)

- **Universe:** large caps you can trade after hours with spreads under about 10 bps (the 77-name list in the lab, or the S&P 100).
- **Signal:** the report comes after the close. By **5:00 pm**, the price is at least **4% away from the 4:00 close**.
- **Trade:** at 5:00-5:05 pm, a marketable *limit* order in the direction of the move (limit about 0.3% through the last price; no market orders after hours). **Exit at the next 9:30 open** (a limit near the pre-market price at 9:25, or market-on-open if your broker allows it).
- **Drops matter most.** If you can't short after hours (Robinhood and Moomoo can't overnight; IBKR can, with a borrow), use the rule to **sell longs you hold into the first hour instead of waiting for the morning**, and to **stop buying the dip** that night.
- **Sizing:** per-trade spread of outcomes is large (standard deviation about 4%, one short went 8% against). Use **5% of the portfolio per trade** (10% at most), at most 3 open at once, and never more than about 1% of the stock's 4-5 pm dollar volume. At 5% a trade, about 94 trades a year at +0.88% each adds roughly **4% a year** before taxes. At 10% a trade, about 8%.
- **Risks:** the call or guidance at 5 pm can flip the move, so stay out until the call has at least started. After-hours borrow can be unavailable on the hottest names. The edge was measured on 2.8 years and 77 popular names. **Paper-trade it through one earnings season (January-February 2027) before real size.**

### B. Use the night session to protect what you hold (the most practical gain)

What actually changes on Dec 6 is the **reaction window**. Before, a 1 am shock (Aug 5 2024, a China export rule, a Taiwan event, a midnight Truth Social post) meant waiting for 4 am pre-market or the 9:30 open. Now you can act at 9 pm-4 am, through an exchange.

- Have **pre-set "if-then" limits** for the portfolio's biggest positions, for example: if QQQ is down 3% overnight, sell half of the leveraged sleeve. Overnight stops are not guaranteed to exist, so these need to be alerts you act on, or broker-side conditional orders where offered.
- Hedging with QQQ or SPY at night costs about 1.5-2 bps. Hedging single names costs 5-25 bps. **Hedge with index ETFs, not the stock.**
- **Don't panic-buy at 2 am.** Price bands are 20% wide, depth is thin, and the Aug 5 2024 cancellations show fills can be erased.

### C. Night-window sleeve on QQQ or SPY (optional, small)

- Hold QQQ (or SPY) from about **8:00-8:30 pm to 3:30-4:00 am**, every weeknight, **with resting limit orders** (bid at or near the bid, offer at or near the offer). Do not cross the spread both ways, or it keeps nothing (3.3).
- Expect, at best, high single digits a year with drops under 10%. It is a cash-like sleeve, not a core holding. It underperformed buy and hold on risk in 2016-20.
- **Re-measure spreads in January.** If exchange night spreads come in at 1 bp or less for QQQ, this becomes worth more.

### D. Keep doing

- **TQQQ Day + Night** as built. Its night leg's exit at the open beats exiting at 4 am.
- **Dive Zone and Breakout Rider** do not need night trading. Their edges are days to months long.

### E. Don't

- Trade small or mid caps overnight (20-400 bps spreads, 250-share books).
- Chase headlines from a normal news feed after hours, patents included.
- Trade the Sunday-night gap, or "lag" between futures and stocks.
- Use market orders, or count on stop orders, at night.
- Hold leveraged ETFs through the night *because* it is open now. The night premium does not protect you from overnight crashes.

---

## 5. Patent tracking and the overnight news desk

Adi's idea: now that we can trade at night, SharkFin should react instantly to patent and catalyst news. Honest status and a plan:

**What exists today:** there is no patent tracker in the repo (checked all branches). There is:

- `sharkfin/sec_lab.py`: EDGAR 8-K biotech catalysts (trial readouts, PDUFA dates, offerings).
- The News page's per-stock catalyst desk, fed by Yahoo and Google RSS.
- The options lab's "big non-earnings news day" rule. Selling a 1-2 month put after a 7%+ news day was one of the few things that worked.

**What the data says about patents so far:** for large caps, patent news is noise (3.7). Where patents move prices is **small companies whose value is one patent fight** (Netlist, Masimo, ParkerVision and the like) and **drug patents**, where an exclusivity ruling can be worth billions. Those stocks are the least liquid at night.

**When patent news lands** (worth knowing for night trading):

- **USPTO grants are issued every Tuesday** (weekly Official Gazette). Companies usually press-release a meaningful grant around 7-9 am ET. That is the early session, not the night.
- **Jury verdicts and court rulings** often come out late afternoon or evening. The Taction v. Apple verdict was reported on a Sunday night. **These are the ones the night session newly lets you act on.**
- **ITC final determinations, PTAB decisions and Federal Circuit opinions** come out in the daytime, usually mid-morning.

**What a real "overnight catalyst desk" would need** (if you want it built, it is a separate thread):

1. **Primary sources, timestamped to the second:** EDGAR 8-K filings (EDGAR's full-text search; the SEC asks for a contact User-Agent), company press-release wires, USPTO weekly grant data (PatentsView or USPTO bulk data; blocked from this sandbox, reachable from the app server), PACER and docket feeds for verdicts, ITC EDIS. The Alpaca or fiscal.ai feed used here is about 30 minutes late, which is too slow.
2. **A watchlist of "patent-sensitive" names:** small and mid caps with active litigation or a single key patent, plus big pharma exclusivity cases.
3. **A forward test, not a backtest:** log every alert with its exact time and the price available then, and score it after 3 months. That is how the Frontier Lab scoreboard worked.
4. **Liquidity gate:** only alert when the stock's overnight spread is under about 30 bps. Otherwise the alert is just "watch the 9:30 open".

---

## 6. Risk checklist for trading at night

- **Fills can be cancelled** (Blue Ocean, Aug 5 2024, 1:45-3:06 am).
- **Limit orders only.** Unfilled orders die at 4 am. Re-enter in the 4 am session if needed.
- **No auctions** at the night open or close. Your price is whatever the book shows.
- **20% price bands** and halts follow the listing market. Corporate-action halts can last until 8 am.
- **Thin books:** about 250-300 shares at the top for liquid names. Split orders, and never be more than a few percent of the night's volume.
- **Borrow and shorting** overnight vary by broker, and many don't allow it.
- **Broker routing:** until your broker announces it, your "overnight" order probably still goes to an ATS (Blue Ocean, Moon, Bruce), not Nasdaq.
- **The first weeks will be strange:** new venues, new SIP coverage, possible outages. Trade smaller in December.
- **Taxes:** every edge here is short-term. The earnings play's +0.88% a trade is before short-term capital gains tax.

---

## 7. What to re-run later

- **January 2027:** re-sample spreads (`overnight_data.spread_job`) to see whether exchange night sessions tightened them, then re-score play C.
- **After the Jan-Feb 2027 earnings season:** forward-check play A on new reports.
- If wanted: an app feature that alerts at 5:00 pm when a holding or watchlist stock reports and moves 4%+, and a night alert when QQQ moves 2%+ after 9 pm. Both use data SharkFin already pulls.

---

## Sources

- Jones Day, "NYSE and Nasdaq Move to 23-Hour Trading Day" (Sep 2026): https://www.jonesday.com/en/insights/2026/09/nyse-and-nasdaq-move-to-23hour-trading-day-overnight-session-is-an-evolution-but-not-yet-a-revolution
- SEC Release 34-104563, Nasdaq's 23/5 proposal (Jan 2026): https://www.sec.gov/files/rules/sro/nasdaq/2026/34-104563.pdf
- CEO Economy, readiness and broker routing (Nov 29 2026): https://ceoeconomy.com/article/nasdaq-cboe-23-hour-trading-readiness-brokers-clearing
- Yahoo / Euronews, Nasdaq confirms December start: https://finance.yahoo.com/markets/stocks/articles/nasdaq-confirms-23-hour-trading-090517776.html
- KuCoin explainer (Nov 18 2026): https://www.kucoin.com/blog/nasdaq-23-hour-trading-december-2026
- Markets Media, Blue Ocean resumes after cancelling trades (Aug 2024): https://www.marketsmedia.com/blue-ocean-ats-resumes-after-cancelling-trades
- Finder, overnight brokers (Oct 2026): https://www.finder.com/investments/overnight-stock-brokers
- WeekendIndex, 24-hour trading by broker: https://www.weekendindex.com/24-hour-trading/
- USPTO Official Gazette for Patents: https://www.uspto.gov/learning-and-resources/official-gazette/official-gazette-patents
- Data: Alpaca market data (SIP and BOATS bars and quotes, news), Yahoo Finance.
