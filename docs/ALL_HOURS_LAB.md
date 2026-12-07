# Round-the-Clock Markets and Early News: What's Real (Round 2)

SharkFin research, Dec 7 2026. Research only, nothing here is in the app.
Builds on the 23-hour lab from Nov 30 (`/mnt/project-files/overnight-trading/OVERNIGHT_TRADING.md`) and does not redo it.
Code: `sharkfin/allhours_data.py` (downloads) and `sharkfin/allhours_lab.py` (tests), branch `claude/project-thread-eneut3`.
Result tables: `results/` next to this file.

---

## The short version

**1. Did 24-hour stock trading change anything? Not much yet, and probably not for index trades ever.**
Index futures have traded nearly 23 hours a day for decades, and Blue Ocean ATS already handled about $382B of overnight stock trades in 2025. On night one (Sun Dec 6), the new exchange quotes for SPY and QQQ were 1.1 to 1.2 bps wide, exactly what Blue Ocean already quoted on earlier Sunday nights. Single stocks were mixed (TSLA and SMCI tighter, AMD and AAPL wider), and the exchanges showed fewer shares at the best price than Blue Ocean. Overnight is still about 0.9% of US stock volume. **What did change:** single stocks now have a lit, consolidated, exchange-protected market at night, so news that lands while the US sleeps (overseas earnings, policy posts, deals) can be traded by more people. That matters for *reacting and hedging*, not for a new source of profit.

**2. The one new pattern worth paper-trading: bitcoin's US-hours weakness, played through the bitcoin ETF at night.**
Per hour, bitcoin did worse during US stock hours (9:30 am to 4 pm) than at other times in **all six years from 2021 to 2026**, in up years and down years. Since the spot ETFs launched (Jan 2024), holding **IBIT only from the 4 pm close to the next 9:30 open** made 21.8% a year (Sharpe 0.71, worst drop -47%) against 0.4% a year (Sharpe 0.26, worst drop -62%) for holding it all the time, after 1 bp a side. It still lost 45% in 2026's crypto slump, so it is a better way to own bitcoin, not a hedge. Crypto stocks (COIN, MSTR, MARA, RIOT) showed the same night/day split in 2024-26 but **not** in 2021-23, so treat that part as unproven.

**3. Nothing else round-the-clock passed.** Hour-of-day patterns in crypto don't repeat (the 2021-23 and 2024-26 hourly averages are uncorrelated, 0.01), and picking "best hours" loses money after fees. Crypto stocks' 9:30 open already prices bitcoin's overnight move. IBIT on Blue Ocean tracks bitcoin to within about 0.12% at night, so there is no arbitrage. Overseas chip results (ASML, TSMC at 1-2 am) are priced into US chip-equipment stocks by the open.

**4. The earnings rule from round 1 only half survived a fresh test, and that changes the advice.** I re-ran it on 4,795 reports from 428 S&P 500 names the first lab never touched (Feb 2024 to Dec 2026).
- **After-close reports: it failed.** Trading with a 4%+ first-hour move from 5 pm to the next open *lost* 23 bps a trade (545 reports, t -1.3), before even charging real after-hours spreads (median 0.46% at 5 pm). Round 1's +88 bps looks specific to its 77 popular names, or luck. **Don't trade it until it proves itself on paper.**
- **Before-open reports: it held.** When a stock is 4%+ from the prior close an hour after a pre-market report, it kept going to the 9:30 open: +88 bps a trade gross (643 reports, t 5.0, positive in 2024 and 2025-26). Charging each trade **its own real quoted spread** at entry, it survives only in stocks whose pre-market spread is 0.4% or less: **+114 bps a trade, t 2.8, about 44 trades a year**, positive in both 2024 and 2025-26. Across all names it nets only +20 bps (t 1.0), because pre-market spreads on mid-caps are wide (median 0.8%).

**5. Early news: the edge belongs to whoever reads the original source first, in seconds, not to anyone following a relay on X.**
- **Trump's Truth Social posts are the one "follow this person" source with a measurable effect.** Trade and tariff posts during market hours moved SPY 3.6 times its normal 5-minute move (21.6 vs 6.1 bps, 51 posts, Jan 2025 to May 2026). Other posts did nothing. **But after the first 5 minutes there was no edge in following the move** (it reversed as often as it continued). The Apr 9 2025 tariff-pause post is the exception that shows the speed needed: SPY was +2.1% one minute after the post, +3.5% two minutes after, and peaked at +5.9% nine minutes after.
- **The famous X news accounts are relays, and they were late and once wrong.** On Apr 7 2025 SPY jumped 1.3% in the 10:10 am minute and was already up 4.3% when Walter Bloomberg (@DeItaone) posted the false "90-day pause" headline at 10:13. Following that post lost about 4% in the next 25 minutes. I verified the X timestamps by decoding the post IDs.
- **SEC filings (EDGAR) and free news feeds are late.** In 884 big after-close earnings moves, the 8-K hit EDGAR a median 10 minutes after 4 pm, when **80% of the first-hour move was already done**. The free news feed (Alpaca, 2026) first reported these a median 92 minutes after 4 pm. The price moves on the company's own press release on the newswire.
- **X itself can't be tested at scale from here.** The X API is paid and the site is blocked for this sandbox, so I could not pull account histories. I only claim what I could timestamp.

**What to actually do:** paper-trade two things for a quarter: the **IBIT night hold** and the **before-open earnings rule with the 0.4% spread cap**. Stop treating round 1's after-close earnings rule as the top edge. Set a Truth Social alert on tariff/trade words for risk control, not for chasing. Don't pay for X "breaking news" relays as a trading signal.
---
## 1. Is 23-hour stock trading actually changing anything?

**Short answer: for index exposure, no. For single-stock news at night, yes, a little, and mainly in who can trade it, not in what it costs.** The night market existed before Sunday. What's new is that it is now on exchanges, with one consolidated quote and exchange rules.

### What was already there before Dec 6

| Evidence | What it says |
|---|---|
| Index futures (ES, NQ), Bloomberg data since 2015 | Futures already trade 23 hours. The 9 pm-4 am window has about 5% of S&P futures trading but **14% of the day's price movement** (Nasdaq-100: 6% and 12%). Night futures spreads run only about 1.2x (S&P) to 1.5x (Nasdaq) their daytime level, and widened only 20-40% on the riskiest 10% of nights. So index-level news was already being priced overnight, cheaply. |
| Blue Ocean ATS (the overnight venue brokers already used) | About **$382B traded overnight in 2025**. In the Nov 30 lab, its SPY and QQQ quotes were 1.1-1.8 bps wide; single stocks 3-400 bps. |
| SEC staff data (Aug 2026) | Overnight was **0.9% of US stock volume**, with the 10 most active names taking 51% of it (21% in regular hours). Most of it comes from foreign accounts. |
| Academic work on Blue Ocean | Overnight trading carried about **9% of daily price discovery** (more for ETFs), mostly from Asia-Pacific retail (Eaton, Shkilko, Werner). Overnight effective spreads were about 7 cents a share wider than Nasdaq's daytime, and about a third of that is informed trading (Lim 2026). When Blue Ocean went down after Aug 5 2024, affected stocks traded less in the other sessions too. |

### What night one looked like (Sun Dec 6, 9 pm-4 am), measured

Alpaca's SIP feed now carries overnight exchange trades and quotes (it had none before Dec 6). I compared it to Blue Ocean on the same night and on the two previous Sunday nights. Spreads are the median of quotes at 9:30 pm, 11 pm, 1 am and 3:30 am.

| | Exchange quote, night one | Blue Ocean, night one | Blue Ocean, Sun Nov 22 / Nov 29 |
|---|---|---|---|
| SPY | 1.1 bps | 1.2 | 1.1 / 1.2 |
| QQQ | 1.2 | 1.2 | 1.4 / 1.1 |
| NVDA | 6.6 | 11.4 | 6.0 / 6.6 |
| TSLA | 7.7 | 12.9 | 11.5 / 9.4 |
| AAPL | 11.6 | 15.5 | 7.5 / 9.9 |
| AMD | 43 | 49 | 17 / 20 |
| SMCI | 21 | 76 | 42 / 33 |
| IBIT | 5.6 | 7.5 | 5.8 / 5.9 |

- **ETFs: no change.** SPY and QQQ were already about 1 bp wide at night.
- **Single stocks: mixed.** TSLA and SMCI were tighter on the exchanges; AAPL and AMD were wider than a normal Blue Ocean Sunday.
- **Depth is thin.** The exchanges' best quote showed fewer shares than Blue Ocean (QQQ about 200-280 shares vs about 900; TQQQ about 1,100 vs about 6,000).
- **Volume: modest.** Consolidated overnight dollar volume on night one: NVDA $868M, QQQ $542M, IBIT $187M, SPY $156M. Blue Ocean's own share that night was 20-35%. Reports put night one at about 0.9% of a day's volume, the same share as August.
- One night is one night. Big brokers (Fidelity among them) and big institutions held back; the SEC roundtable expects institutions to come in on news nights first.

### So does it matter?

- **If you trade the index:** no. Futures already did this, deeply and cheaply.
- **If you hold single stocks:** it matters on the roughly 25 nights a year that carry half of all overnight price risk (Bloomberg), and on the 44% of weeknights when major company news lands while the US is shut. You can now hedge or exit on an exchange at 1 am instead of waiting for 4 am pre-market or the 9:30 open. That is a risk-control gain, not an edge.
- **Will it kill the night edges from round 1?** The night-return premium and the after-hours earnings drift exist because few people can or will trade then. If institutions really arrive, both should shrink. Nothing on night one suggests that is happening yet. Re-measure in a few months.

---

## 2. New round-the-clock strategy tests

Rules as always: decide with what you knew at the time, fill at a later price, pick on an early window and grade on a later one, count costs. Tests in `tests/test_allhours_lab.py` check that price lookups never use a bar that hadn't finished.

### 2.1 Crypto, the market that never closes (BTC and ETH hourly, 2021 to Dec 2026)

**Where in the week bitcoin makes and loses money** (log return per year, by US stock session; t-stats in `results/crypto_segments.csv`):

| | US stock hours 9:30-4 | US pre/after 4-9 am, 4-8 pm | US night 8 pm-4 am | Weekend |
|---|---|---|---|---|
| BTC 2021-23 | -11% | +11% | +1% | +14% |
| BTC 2024-26 (ETF era) | **-24%** | **+22%** | -8% | +11% |
| ETH 2024-26 | **-55%** (t -2.4) | +34% (t 1.9) | -2% | +3% |

Per hour of exposure, **bitcoin did worse in US stock hours than in other hours in every year 2021-2026** (6 of 6; ETH 5 of 6). That includes 2022 and 2026, which were down years. It is not something I picked from many tries; it is the first split I looked at, and it holds year by year.

**Hour-of-day "seasonality" is noise.** The hourly averages in 2021-23 and 2024-26 are uncorrelated (BTC 0.01, ETH -0.13). Holding only the 3, 6 or 12 best hours picked on 2021-23 lost 61-94% a year in 2024-26 after a 10 bp round trip per block (1,100-2,600 trades a year). The one hour that was positive in both eras (5-6 pm New York, about +4 bps) is a single hour out of 24 and below any retail cost.

**Trading bitcoin's US-hours weakness directly doesn't pay.** Selling at 9:30 and buying back at 4 every weekday costs about 25% a year at 10 bps a round trip, more than the gap in most years.

### 2.2 Bitcoin ETF and crypto stocks: hold them at night, not in the day

The cheap way to act on 2.1 is IBIT, which you can buy at the 4 pm close and sell at the 9:30 open with auction orders for about 1 bp a side.

| Hold only close to open, after costs | 2024 | 2025 | 2026 (to Dec 7) | 2024-26 a year | Sharpe | Worst drop |
|---|---|---|---|---|---|---|
| IBIT nights only | +147% | +30% | -45% | **+21.8%** | **0.71** | -47% |
| IBIT held all the time | +98% | -7% | -46% | +0.4% | 0.26 | -62% |
| IBIT days only (9:30-4) | -30% | -35% | -11% | | | |

Crypto stocks, nights only vs held, 3 bps a side:

| | 2021-23 nights / held (a year) | 2024-26 nights / held (a year) |
|---|---|---|
| MSTR | +5% / +14% | **+42% / +1%** |
| COIN | -43% / -21% | +4% / -18% |
| MARA | +22% / +29% | +20% / -42% |
| RIOT | +20% / -2% | +42% / +4% |
| QQQ (for reference) | -4% / +11% | +14% / +17% |

How much to believe it:
- **For IBIT:** the underlying pattern (2.1) held for six years, and the ETF version is cheap to run. But it is three years, one of them a 45% loss, so it is a better way to hold bitcoin, not a safe one. The likely cause is US-hours selling (ETF outflows and US-based sellers act in US hours), which could fade if it gets crowded.
- **For crypto stocks:** in 2021-23 nights-only was *worse* than holding for 3 of 4. The 2024-26 win is the ETF era only. Unproven.
- Daily round trips mean short-term gains for taxes. Put it in a tax-advantaged account if you try it.

### 2.3 Does the crypto-stock open price bitcoin's night correctly?

Signal at 9 am: how far a stock's opening gap differs from what bitcoin's 4 pm-9 am move implies (beta fitted on 2021-23 only). Trade open to close, fading or following the difference (direction and threshold picked on 2021-23), 10 bps a round trip.

- **IBIT opens exactly where bitcoin says** (correlation 0.99). Nothing to trade.
- For COIN, MSTR, MARA, RIOT, no rule worked in both windows. COIN's best "fade" made +97 bps a trade in 2021-23 and -7 bps after. MSTR at a 3% gap made +198 bps after but +12 before. With 18 rule-and-stock combinations tried, one positive t of 2.2 is what chance gives you.

### 2.4 Bitcoin ETF vs bitcoin on Blue Ocean at night (Sep 2024 to Dec 2026)

Does IBIT drift away from bitcoin overnight and snap back by the open? **No.** At each overnight hour, IBIT's distance from bitcoin since 4 pm had a standard deviation of only **0.12%**, and gaps over 0.5% happened 5 times in 558 nights (fading them lost). COIN and MSTR wander about 1.1% from bitcoin at night, but that is their own news, and fading it did not pay reliably once Blue Ocean's 20-25 bps COIN spread is counted.

### 2.5 Overseas chip results while the US sleeps (ASML ~1 am ET, TSMC ~2 am ET, 2021-2026)

Bloomberg showed ASML's 1 am results move Lam, Applied and KLA before the US open. Can you trade that? Signal: the ADR's move from the 4 pm close to 5 am (first pre-market hour). Trade AMAT, LRCX, KLAC or SMH in the same direction from 5 am to the open, or to the close, 20 bps round trip.

- 47 reports; 21 with a 3%+ ADR move by 5 am.
- The peers had already moved about half as much as the ADR by 5 am, and their gap at the open tracked the ADR (correlation 0.63-0.70).
- Trading the rest: -8 to +20 bps from 5 am to the open (t below 0.7), and open to close was negative on average. **Nothing there.**
- The exchange night session lets you trade these stocks at 1-2 am now, right when the results land. With only 4-8 events a year and no follow-through, that is for hedging a chip position, not for profit.

### 2.6 After-hours earnings, out of sample

Round 1's best edge was "trade with a 4%+ after-hours earnings move at 5 pm, exit at the next open" (+88 bps, 263 reports, 77 popular large caps). A rule found on one set of stocks should work on others if it's real, so I re-ran the exact rule on **every S&P 500 member not in that list** (428 names, 2,042 after-close and 2,753 before-open reports, Feb 2024 to Dec 2026, release times from Yahoo, 5-minute extended-hours bars from Alpaca).

**After-close reports (net of 20 bps, which is generous; the real median 5 pm spread on these names was 0.46%):**

| Enter | Exit | Reports | Avg bps | t | 2024 | 2025-26 |
|---|---|---|---|---|---|---|
| 4:30 pm | next open | 502 | -32 | -1.4 | -28 | -34 |
| **5:00 pm** | **next open** | **545** | **-23** | **-1.3** | +15 | -41 |
| 5:00 pm | next close | 545 | -39 | -1.4 | +68 | -88 |
| 6:00 pm | next open | 551 | -3 | -0.2 | +10 | -10 |
| 8:00 pm | next open | 416 | -12 | -0.7 | -16 | -10 |

No version works. Splitting by liquidity (top third by 4-5 pm dollar volume: -20 bps) or by move size didn't rescue it. **So the after-close rule is not a general effect.** It may still be real for the most-watched mega-caps (the original 77), but one 2.8-year sample with t 3.4 among many tries is exactly what a lucky result looks like. Downgrade it to "paper-trade only, mega-caps only."

**Before-open reports** (signal: 60 minutes after the release, at least 4% from the prior close; enter at the first trade after that; exit at the 9:30 open):

| Cost model | Reports | Avg bps | t | Win rate |
|---|---|---|---|---|
| Flat 20 bps | 643 | +88 | 5.0 | 59% |
| Flat 60 bps | 643 | +48 | 2.7 | 55% |
| Own spread (half at entry + 5 bps open auction), all names | 592 | +20 | 1.0 | 52% |
| Own spread, only if entry spread ≤ 0.2% | 43 | +84 | 1.8 | 65% |
| **Own spread, only if entry spread ≤ 0.4%** | **124** | **+114** | **2.8** | **60%** |
| Own spread, only if entry spread ≤ 0.8% | 294 | +75 | 2.7 | 56% |

With the 0.4% spread cap: 2024 +120 bps (36 trades, t 2.3), 2025-26 +112 bps (88 trades, t 2.1); pops +107, drops +123. Round 1 saw the same shape on its 81 before-open reports (+93 bps). **This is the most robust earnings edge across both labs.** You check the spread live before trading, so the filter uses nothing from the future. It costs about 3-4 tries of spread caps, which is why I'd still call it "promising" rather than proven.

How to run it: watch pre-market reports (most land 6-8 am ET). At release + 60 minutes, if the stock is 4%+ from yesterday's close **and** its quoted spread is under 0.4%, buy (or short) with a limit at the touch, and sell in the opening auction (market-on-open). About 44 trades a year. Size small: the standard deviation per trade is about 4%.

---

## 3. Early news sources: who is early, who is right, and can you use it?

### What I could and couldn't check

- **X (Twitter):** the X API costs money and x.com is blocked from this sandbox, so I could not pull post histories for accounts like Walter Bloomberg (@DeItaone), FirstSquawk, unusual_whales or ZeroHedge, and I make **no account-level claims** beyond the case below. One useful trick for later: every X post ID contains its creation time to the millisecond (`(id >> 22) + 1288834974657` = Unix ms), so any post you can see can be timestamped exactly and lined up with prices.
- **Truth Social:** a public archive of every Trump post with timestamps (CNN keeps it live; the GitHub copy I used runs to May 2 2026) let me test him properly against SPY minute bars.
- **SEC EDGAR:** acceptance times for every 8-K are public, so I tested filings against prices.
- **News feeds:** Alpaca's news feed (Benzinga and others) has timestamps only from Apr 29 2026 on this account, and round 1 found it lands on :01 and :31, so it runs up to 30 minutes late.

### 3.1 Following one person: Trump on Truth Social vs SPY (Jan 20 2025 - May 2026)

391 posting moments during market hours (first post in any 30-minute burst). Price before the post is the last minute that closed *before* the post's minute, so nothing peeks.

| Post topic | Posts | SPY move in first 5 min | Normal 5-min move, same clock time | Ratio | Average direction |
|---|---|---|---|---|---|
| Trade / tariffs / China | 51 | 21.6 bps | 6.1 bps | **3.6x** | +1.7 bps (t 0.2) |
| Fed / rates | 10 | 7.8 | 7.9 | 1.0x | |
| Everything else | 329 | 6.1 | 6.2 | 1.0x | |

- **Only trade posts move the market,** and they move it a lot. Everything else he posts is noise for prices.
- **Direction can't be guessed from the topic** (average signed move about zero), and **following the first 5-minute move did not pay:** across all posts, trading in the direction of the first 5 minutes from minute 5 to minute 30 or 60 lost 7-23 bps a trade in Jan-Jun 2025 (the tariff peak). Trade posts alone were mixed (-10 to +16 bps on 5-18 posts), and the later positive numbers rest on 1 to 17 posts.
- **Night posts (8 pm-4 am) barely moved QQQ on Blue Ocean** (12 bps vs 8 normal, 18 trade posts) and following them lost 8 bps a trade.

The minute paths show why. On **Apr 9 2025**, the pause post landed at 1:18:40 pm. SPY minute closes vs 1:15 pm: 1:18 -0.5%, **1:19 +2.1%, 1:20 +3.5%**, peak 1:27 +5.9%. Acting by 1:20 still caught about 2.4 more points that day, but only because it was the biggest policy reversal of the year and you were reading the post itself. On **Oct 10 2025** the China post at 10:57:52 am took SPY down about 1% within five minutes and it kept falling into the close (-2.7% day).

**Verdict:** a Truth Social alert on tariff/trade words is worth having **for risk** (cut leverage, hedge with QQQ or SPY, which cost 1-2 bps day or night). It is not a strategy: you can't know the direction from the words, and the first minute or two goes to machines reading the same post.

### 3.2 The relays: the Apr 7 2025 "90-day pause" headline

Timeline (CNN's reconstruction, X timestamps checked from post IDs, SPY minute closes vs 10:05 am from Alpaca):

| Time (ET) | What happened | SPY |
|---|---|---|
| ~8:30 am | Hassett on Fox: "the president is going to decide what the president is going to decide" | |
| 10:09 | Trading desks start passing the misread headline (per the small account that posted first) | -0.3% |
| **10:10** | | **+1.3%** |
| 10:11 | First X post, "Hammer Capital" (~1,000 followers) | +2.4% |
| **10:13** | **Walter Bloomberg (@DeItaone) posts it** | **+4.3%** |
| 10:15 | CNBC reads it on air | +4.1% |
| 10:17 | Peak | +5.5% |
| 10:19 | Reuters flash, citing CNBC | +3.7% |
| 10:37 | Gone | -0.1% |
| 10:38:00 | White House rapid-response account calls it fake (time from post ID) | -0.4% |

- **The X account was a follower of the price, not a leader.** By its post, more than half of the spike was done (SPY was +3.0% at the end of 10:12 and +4.3% at the end of 10:13; the peak was +5.5%).
- **It was wrong.** Buying on its post lost about 4% in 25 minutes. Reuters withdrew its alert at 12:28 pm.
- This is the general pattern for "breaking news" accounts: they copy terminal headlines a few seconds to minutes after professional desks see them, and they repeat mistakes as fast as facts.

### 3.3 SEC filings vs the price (after-close earnings 8-Ks)

884 after-close reports with a 2%+ move by 5 pm and an earnings 8-K (item 2.02) accepted between 3:30 and 8 pm the same day (EDGAR acceptance times from each company's filing index).

| | 10th pct | Median | 90th pct |
|---|---|---|---|
| 8-K accepted, minutes after 4:00 pm | 3 | **10** | 32 |
| Share of the 5 pm move already done when the 8-K was accepted | 0% | **80%** | 133% |
| Share done by 4:05 pm | -10% | 1% | 91% |

Prices barely moved by 4:05 (most releases come out a few minutes after the bell), then moved on the **press release on the newswire**, and the 8-K usually followed a few minutes later. Only 18% of filings landed within 5 minutes of 4 pm. **EDGAR is a confirmation source, not an early one,** for earnings. (For 8-Ks that are *not* also press releases, such as some executive departures or contract filings, EDGAR can be first, but I didn't test those here.)

The free news feed was much later still: for the 142 big after-close moves since Apr 29 2026, the first headline in Alpaca's feed (all from fiscal.ai) came a median **92 minutes** after 4 pm (10th percentile 32 minutes).

### 3.4 Which sources to watch, ranked by what the evidence supports

| Tier | Source | Early? | Reliable? | Use it for |
|---|---|---|---|---|
| 1. Original source | Company press release on the wire (Business Wire, PR Newswire, GlobeNewswire), the company's IR page | First | Yes | The after-hours earnings rule. This is what moves the price. |
| 1. Original source | Fed statements (2:00 pm), BLS data (8:30 am), Treasury | Scheduled to the second | Yes | Know the calendar; machines trade the first second. |
| 1. Original source | Trump's Truth Social (trade/tariff posts) | First for policy | It is the policy | Risk alerts (3.1). |
| 2. Filings | SEC EDGAR 8-K | See 3.3 | Yes | Detail and confirmation, not speed. |
| 3. Reporters with a record | e.g. WSJ's Nick Timiraos on the Fed: his Jun 13 2022 "75 bp hike" story moved rate futures to price 75 bp before the meeting | Hours to days early on policy | Usually right, but it's a leak | Rates and Fed-week positioning. I couldn't test a track record systematically. |
| 4. Relays on X | @DeItaone (Walter Bloomberg), FirstSquawk, unusual_whales, ZeroHedge | Seconds to minutes **after** professional terminals | Mostly, with famous misses (Apr 7 2025) | Awareness only. Never a trigger. |
| 5. Retail news apps and free feeds | Yahoo, Benzinga via Alpaca | Minutes to 30 min late | Yes | Research, not timing. |

An academic study of the SEC's old filing feed found prices took **minutes**, not seconds, to absorb filings, and that traders who saw filings 100 seconds earlier earned about 6-9 bps more per 100 seconds of head start. The edge in news is measured in seconds and belongs to whoever has the fastest feed of the *original* document.

---
## 4. Playbook

| Idea | Verdict | How |
|---|---|---|
| **IBIT night hold** | Paper-trade, then a small sleeve | Market-on-close buy at 4 pm, market-on-open sell at 9:30, weekdays. Replaces (not adds to) any bitcoin you'd hold anyway. Expect big drops in crypto bear markets (-45% in 2026). |
| **Before-open earnings continuation, tight spreads only** | Paper-trade through the Jan-Feb 2027 season | See 2.6. ~44 trades a year, about 5% of the portfolio a trade, at most 3 at once. |
| After-close earnings continuation (round 1) | **Downgraded** | Failed on 428 new names. Mega-caps only, paper only. |
| Truth Social trade/tariff alert | Use for risk | On a trade post: don't add risk for 30 minutes; hedge with SPY/QQQ (1-2 bps day or night) if you're leveraged. |
| Night session for single-stock news | Use for risk | Exit or hedge on an exchange at night instead of eating the opening gap. Limit orders only; depth is a few hundred shares. |
| Crypto hour-of-day, crypto-stock gap fades, IBIT vs BTC arbitrage, overseas chip results | Don't | No edge after costs (2.1-2.5). |
| Following X relay accounts | Don't | Late, and sometimes wrong (3.2). |

## 5. Honesty notes

- **How many things I tried:** about 60 rule variants across this lab (3 hour-rule sizes x 2 coins, 18 crypto-stock gap rules, 9 IBIT/COIN/MSTR night rules, 12 chip rules per threshold x 3 thresholds, 24 Truth Social follow rules, 5 earnings entry times x 2 exits x 2 kinds, 3 spread caps). With that many tries, a t of 2 means little on its own. The two survivors earn their place differently: the bitcoin US-hours pattern holds **year by year for six years**, and the before-open earnings rule **replicated on a different set of stocks** from round 1 and holds in both periods.
- **No deflated Sharpe clears for the IBIT night hold** on three years of data (Sharpe 0.71 vs 0.26 for holding, on one asset); it rests on the 6-year bitcoin pattern, not on IBIT's own short history.
- **Earnings release times come from Yahoo,** which is sometimes off by an hour or stamps a default time. Signals wait 60 minutes after the stamped time, which absorbs small errors.
- **Fills:** entries use the first 5-minute bar's opening trade after the signal, plus half the quoted spread where I measured it. Real fills in thin pre-market books can be worse for size.
- **Survivorship:** the earnings sample is today's S&P 500, so stocks that left the index since 2024 are missing.
- **Night one is one night.** The exchange-vs-Blue Ocean comparison should be re-run after a month of data.

## 6. What to re-run later

- Night-session spreads and volume after a month (Jan 2027): `allhours_data.first_nights_job` with more nights.
- Before-open earnings rule on the Jan-Feb 2027 season, live quotes, before any real money.
- IBIT night hold: keep a running record; stop if US-hours returns stop lagging for a full year.

## Sources

- Bloomberg Professional, "Why 23x5 trading is a bigger shift than overnight volume suggests" (Nov 25 2026): https://www.bloomberg.com/professional/insights/data/why-23x5-trading-is-a-bigger-shift-than-overnight-volume-suggests/
- SEC staff memo, Roundtable on Preparations for 24-Hour Trading, supporting data (Sep 2026): https://www.sec.gov/files/2026_TM_Overnight_Trading_Roundtable_Memo_090926.pdf
- Eaton, Shkilko, Werner, "Nocturnal Trading": https://haslam.utk.edu/wp-content/uploads/2024/11/Eaton-Paper.pdf
- Lim, "Overnight Adverse Selection: Evidence from Blue Ocean ATS and NASDAQ" (SSRN 2026): https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6610883
- Navnoor Bawa, "Nasdaq's Night Session Enters a Market Blue Ocean ATS Already Built" ($382B in 2025): https://www.navnoorbawaresearch.com/p/nasdaqs-night-session-enters-a-market
- Night one coverage: https://mlq.ai/news/23-hour-us-stock-trading-opens-nvidia-leads-night-one-systems-normal/ , https://thedeepdive.ca/us-stock-exchanges-open-23-hour-trading-week-as-citi-fidelity-and-blackrock-hold-back , https://www.nasdaq.com/press-release/us-stock-trading-now-runs-23-hours-day-five-days-week-2026-12-07
- Apr 7 2025 timeline: CNN via WTTW https://news.wttw.com/2025/04/07/how-actual-fake-news-x-caused-real-market-whiplash-monday-morning , TechCrunch https://techcrunch.com/2025/04/07/how-one-tweet-wreaked-havoc-on-the-stock-market , PolitiFact https://www.politifact.com/factchecks/2025/apr/08/tweets/trump-hassett-tariff-pause-stock-market-rally-x/
- Truth Social archive: https://github.com/stiles/trump-truth-social-archive (live copy at ix.cnn.io/data/truth-social/)
- Jackson et al., "How Quickly Do Markets Learn?" (SEC filing dissemination): https://law.yale.edu/sites/default/files/area/workshop/leo/document/Jackson_howquicklydomarketslearn.pdf
- WSJ 75 bp report, Jun 13 2022 (via CNBC): https://www.cnbc.com/2022/06/13/fed-reportedly-may-hike-rates-by-three-quarters-of-a-point-this-week.html
- Data: Alpaca (crypto, SIP and Blue Ocean bars and quotes, news), Yahoo (earnings dates), SEC EDGAR (8-K acceptance times).
