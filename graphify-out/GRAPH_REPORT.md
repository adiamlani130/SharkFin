# Graph Report - SharkFin  (2026-12-07)

## Corpus Check
- 100 files · ~195,508 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 69 file(s) not represented in the graph (top: .csv 66, (none) 1, .toml 1)
- WARNING: 69 of 184 files seen (38%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2286 nodes · 5998 edges · 91 communities (80 shown, 11 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 190 edges (avg confidence: 0.85)
- Token cost: 156,881 input · 0 output

## Graph Freshness
- Built from commit: `046aedf3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Valuation & Quality Scores
- _intraday_ttl
- sec_lab.py
- builder.py
- App Pages & Landing Animation
- forecasting.py
- allhours_lab.py
- neuro_lab.py
- breakout_rider.py
- overnight_lab.py
- day_night.py
- overnight_data.py
- DataFrame
- sentiment.py
- data.py
- test_app.py
- test_audit.py
- pathlib
- nq_regimes.py
- neat_core.py
- sharkfin/portfolio.py
- surface
- factors.py
- catalyst_lab.py
- steps
- walkforward.py
- nq_gex_plays.py
- research.py
- nq_lab.py
- Day
- test_nq_lab.py
- leader_dip.py
- run
- indicators.py
- pandas
- assess
- Sign-in and private portfolios: setup
- prefetch
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- drivers.py
- MCP Servers
- Current Logo
- vault.py
- sharkfin/playbook.py
- main
- Offline Test Design
- test_core.py
- backtest.py
- ui.py
- SharkFin audit, Dec 4 2026
- Results
- ttl_cache
- risk.py
- Round-the-Clock Markets and Early News: What's Real (Round 2)
- edge_lab.py
- swing.py
- targets.py
- pandas
- market_today.py
- voice.py
- stage_rules
- frontier_build.py
- sys
- kalshi_daily
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- store.py
- daily_cash
- test_catalyst_lab.py
- theme_turn
- test_catalyst_lab.py
- alerts.py
- 2. How the Speculation Radar finds themes, and whether that works
- describe
- scanner.py
- levels.py
- test_store.py
- Voice commands and screenshot import
- streamlit
- ping
- numpy
- load
- fakes.py

## God Nodes (most connected - your core abstractions)
1. `Financials` - 39 edges
2. `ttl_cache()` - 39 edges
3. `_line()` - 28 edges
4. `catalysts_view()` - 25 edges
5. `build_tab()` - 25 edges
6. `main()` - 25 edges
7. `backtest()` - 23 edges
8. `_sw()` - 22 edges
9. `quality_metrics()` - 22 edges
10. `main()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `6. What to re-run later` --references--> `first_nights_job()`  [INFERRED]
  docs/ALL_HOURS_LAB.md → sharkfin/allhours_data.py
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `2. The live scan matches the backtest` --references--> `recent_miss()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/leader_dip.py

## Import Cycles
- 2-file cycle: `sharkfin/data.py -> sharkfin/vault.py -> sharkfin/data.py`

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (91 total, 11 thin omitted)

### Community 0 - "Valuation & Quality Scores"
Cohesion: 0.06
Nodes (29): core_long_checklist(), net_buyback_yield(), altman_z(), dcf(), DCFResult, default_growth(), Financials, implied_prices() (+21 more)

### Community 1 - "_intraday_ttl"
Cohesion: 0.40
Nodes (3): _intraday_ttl(), test_intraday_cache_is_short_while_the_market_is_open(), f()

### Community 2 - "sec_lab.py"
Cohesion: 0.08
Nodes (27): clean_text(), _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main() (+19 more)

### Community 3 - "builder.py"
Cohesion: 0.11
Nodes (22): _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value(), Indicator, knobs() (+14 more)

### Community 4 - "App Pages & Landing Animation"
Cohesion: 0.06
Nodes (40): SharkFin README, AI Analyst Research Note (Claude), Alpaca Market Data (read-only), Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation (+32 more)

### Community 5 - "forecasting.py"
Cohesion: 0.08
Nodes (17): ArimaModel, BayesianDrift, DampedTrendETS, ensemble_forecast(), fit_garch(), nll(), ForecastResult, _garch_recursion() (+9 more)

### Community 6 - "allhours_lab.py"
Cohesion: 0.11
Nodes (27): ann_stats(), btc_at(), btc_open_gap(), chip_overnight(), crypto_closes(), crypto_day_night_by_year(), crypto_hour_rule(), crypto_hour_stability() (+19 more)

### Community 7 - "neuro_lab.py"
Cohesion: 0.11
Nodes (9): load_px(), market_features(), OverlayTask, raw_features(), sharpe(), StatArbTask, stats_of(), TimingTask (+1 more)

### Community 8 - "breakout_rider.py"
Cohesion: 0.22
Nodes (8): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), walk_forward(), evaluate(), test_breakout_rider_signals_need_a_new_high()

### Community 9 - "overnight_lab.py"
Cohesion: 0.11
Nodes (25): boats_night(), classify(), decomposition(), earnings_paths(), earnings_table(), _hour_vwap(), lead_lag(), _load() (+17 more)

### Community 10 - "day_night.py"
Cohesion: 0.12
Nodes (17): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+9 more)

### Community 11 - "overnight_data.py"
Cohesion: 0.13
Nodes (16): event_windows(), one(), earn_bars(), entry_spreads(), alpaca_bars(), bars_cached(), one(), fetch() (+8 more)

### Community 12 - "DataFrame"
Cohesion: 0.09
Nodes (22): could_run_tab(), _col(), core_long_screen(), could_run(), earnings_beat_flag(), earnings_summary(), filing_change(), html_to_text() (+14 more)

### Community 13 - "sentiment.py"
Cohesion: 0.19
Nodes (10): aggregate_sentiment(), BM25, dedupe(), hours_old(), is_noise(), label(), rank_articles(), score_text() (+2 more)

### Community 14 - "data.py"
Cohesion: 0.05
Nodes (47): all_symbols(), alpaca_bars(), chunk(), alpaca_daily(), _alpaca_get(), alpaca_keys(), _cached_panel(), _copy() (+39 more)

### Community 15 - "test_app.py"
Cohesion: 0.20
Nodes (19): _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_page_renders(), test_playbook_every_view_and_scan() (+11 more)

### Community 16 - "test_audit.py"
Cohesion: 0.13
Nodes (12): 2. The live scan matches the backtest, _bought_by(), _panel(), _scramble_after(), test_breakout_live_reading_matches_the_backtest_signal(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_broken_price_feeds_are_dropped_but_real_crashes_are_kept(), test_dive_zone_backtest_is_blind_to_later_prices() (+4 more)

### Community 17 - "pathlib"
Cohesion: 0.12
Nodes (10): reload_changed_sharkfin(), crypto_bars(), earnings_dates(), fetch(), first_nights_job(), _per_symbol(), sec_8k_times(), sec_cik_map() (+2 more)

### Community 18 - "nq_regimes.py"
Cohesion: 0.10
Nodes (20): evaluate(), swing_returns(), _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix() (+12 more)

### Community 19 - "neat_core.py"
Cohesion: 0.11
Nodes (14): genome_from_json(), activate(), Config, Conn, Genome, Innovations, Neat, Node (+6 more)

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.15
Nodes (13): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+5 more)

### Community 21 - "surface"
Cohesion: 0.09
Nodes (20): download(), surface(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions(), fit_merton() (+12 more)

### Community 22 - "factors.py"
Cohesion: 0.06
Nodes (34): stock_ratings(), backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame() (+26 more)

### Community 23 - "catalyst_lab.py"
Cohesion: 0.18
Nodes (13): beat_model(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table(), _hold_for(), _hold_until() (+5 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 25 - "walkforward.py"
Cohesion: 0.11
Nodes (13): gate_grid(), _day(), Fold, folds(), grid(), _neighbours(), pick(), run() (+5 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.10
Nodes (21): bs(), _call_wall_fade(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied() (+13 more)

### Community 27 - "research.py"
Cohesion: 0.09
Nodes (18): stat(), tile(), index_panel(), market_beta(), peer_table(), sector_etf_prices(), zone_study(), analyst_data() (+10 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.12
Nodes (29): atr(), buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized() (+21 more)

### Community 29 - "Day"
Cohesion: 0.17
Nodes (17): updown(), bollinger_fade(), bracket(), Day, _day(), day_long_only(), ema_cross_5m(), _ema_rows() (+9 more)

### Community 30 - "test_nq_lab.py"
Cohesion: 0.13
Nodes (16): evaluate(), day_view(), cut(), test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day(), _market(), _settings(), _signal() (+8 more)

### Community 31 - "leader_dip.py"
Cohesion: 0.11
Nodes (22): _align(), backtest(), _band(), latest(), market_on(), _members(), percentile_against(), plus_frames() (+14 more)

### Community 32 - "run"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 33 - "indicators.py"
Cohesion: 0.11
Nodes (24): build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema(), hurst_exponent() (+16 more)

### Community 34 - "pandas"
Cohesion: 0.10
Nodes (18): bundled_misses(), drop_recent_misses(), missed_recently(), misses_from_histories(), recent_miss(), report_days(), test_missed_recently_covers_the_same_sessions_as_the_backtest(), closes() (+10 more)

### Community 35 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 36 - "Sign-in and private portfolios: setup"
Cohesion: 0.33
Nodes (5): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Moving to your own domain later, Sign-in and private portfolios: setup

### Community 37 - "prefetch"
Cohesion: 0.25
Nodes (7): _is_empty(), prefetch(), deco(), cached(), wrapper(), fresh(), fetch_all()

### Community 38 - "Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)"
Cohesion: 0.12
Nodes (16): 1. The NEAT engine (`sharkfin/neat_core.py`), 2. What evolution found, 3. Merton jump-diffusion (`sharkfin/jump_lab.py`), A+ and B+: with VIX term structure and jump features as inputs, A. ETF timing from raw bars: no edge, B. Stock stat-arb from raw bars: no better than noise, C. Evolved exposure overlay for Dive Zone and Breakout Rider: failed, Code and files (+8 more)

### Community 39 - "drivers.py"
Cohesion: 0.21
Nodes (7): drivers(), earnings_record(), estimate_trend(), _naive(), _num(), _tone(), test_drivers_earnings_record_and_estimates()

### Community 40 - "MCP Servers"
Cohesion: 0.50
Nodes (3): alphavantage, context7, firecrawl

### Community 41 - "Current Logo"
Cohesion: 0.67
Nodes (4): SharkFin Brand Identity (finance / stock-gains theme), SharkFin Logo, Shark Fin Over Waves Icon, SharkFin Wordmark (rising chart line in 'i')

### Community 42 - "vault.py"
Cohesion: 0.15
Nodes (10): _bad(), _broken(), broken_columns(), build(), fill(), fill_close(), _from_alpaca(), load() (+2 more)

### Community 43 - "sharkfin/playbook.py"
Cohesion: 0.16
Nodes (15): both_view(), best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix() (+7 more)

### Community 44 - "main"
Cohesion: 0.09
Nodes (12): deflated_sharpe(), fetch(), first_usable(), _folds_beating_cash(), intraday_frames(), load(), main(), rotation() (+4 more)

### Community 47 - "test_core.py"
Cohesion: 0.06
Nodes (21): fair_value_summary(), forward_growth(), _earn_table(), _one_day_matrix(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_drawdown_simple(), test_earnings_factors_use_only_past_reports() (+13 more)

### Community 48 - "backtest.py"
Cohesion: 0.31
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 49 - "ui.py"
Cohesion: 0.04
Nodes (54): catalysts_view(), _filings(), render(), _tone_line(), switch_strip(), card(), pct(), stage_pill() (+46 more)

### Community 50 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.18
Nodes (9): 1. Look-ahead: none found, 3. A cash-timing shortcut in the engine (fixed: see section 8), 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026 (+1 more)

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 55 - "ttl_cache"
Cohesion: 0.06
Nodes (35): br_backtest(), ld_backtest(), factor_backtest(), get_universe(), leader_dip_run(), todays_signals(), tech_universe(), download_ohlcv() (+27 more)

### Community 56 - "risk.py"
Cohesion: 0.18
Nodes (15): summarize(), annualized_return(), annualized_vol(), beta_alpha(), blume_adjusted_beta(), calmar_ratio(), cornish_fisher_var(), drawdown_series() (+7 more)

### Community 57 - "Round-the-Clock Markets and Early News: What's Real (Round 2)"
Cohesion: 0.08
Nodes (23): 1. Is 23-hour stock trading actually changing anything?, 2.1 Crypto, the market that never closes (BTC and ETH hourly, 2021 to Dec 2026), 2.2 Bitcoin ETF and crypto stocks: hold them at night, not in the day, 2.3 Does the crypto-stock open price bitcoin's night correctly?, 2.4 Bitcoin ETF vs bitcoin on Blue Ocean at night (Sep 2024 to Dec 2026), 2.5 Overseas chip results while the US sleeps (ASML ~1 am ET, TSMC ~2 am ET, 2021-2026), 2.6 After-hours earnings, out of sample, 2. New round-the-clock strategy tests (+15 more)

### Community 58 - "edge_lab.py"
Cohesion: 0.05
Nodes (52): _market_gap(), baseline_events(), _both(), breakout_confluences(), combos(), confluences(), download(), get() (+44 more)

### Community 59 - "swing.py"
Cohesion: 0.17
Nodes (10): _add(), C(), about(), clean(), _frame(), rule_checks(), rules(), scan() (+2 more)

### Community 60 - "targets.py"
Cohesion: 0.29
Nodes (4): entry_range(), _ok(), price_target(), rsi_pullback_price()

### Community 61 - "pandas"
Cohesion: 0.22
Nodes (10): _bars(), test_btc_at_uses_closed_hourly_bars(), test_changing_later_prices_does_not_change_the_signal(), test_entry_is_at_or_after_signal_time(), test_price_at_uses_only_bars_that_ended(), test_segments_cover_every_hour_once(), _daily(), test_night_rule_signal_uses_only_the_close_before_the_night() (+2 more)

### Community 62 - "market_today.py"
Cohesion: 0.16
Nodes (8): breadth(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret(), sector_leaders(), street_view()

### Community 63 - "voice.py"
Cohesion: 0.17
Nodes (9): _clean(), Command, _component(), mic(), _num(), parse(), speak_button(), transcribe() (+1 more)

### Community 64 - "stage_rules"
Cohesion: 0.19
Nodes (8): breadth_setups(), first_in(), _forward(), _perf(), _portfolio(), stage_panel(), stage_rules(), test_first_in_takes_one_entry_per_episode()

### Community 65 - "frontier_build.py"
Cohesion: 0.23
Nodes (7): evolve_all(), _genome(), genome_json(), original_s1(), original_s2(), publish(), tag_of()

### Community 66 - "sys"
Cohesion: 0.38
Nodes (3): make_ohlcv(), ohlcv(), price_panel()

### Community 69 - "json"
Cohesion: 0.22
Nodes (7): rules_key(), api_key(), available(), _default(), stream_answer(), stream_report(), _write_file()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.10
Nodes (11): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), offline(), test_claude_reply_is_cleaned() (+3 more)

### Community 72 - "store.py"
Cohesion: 0.20
Nodes (12): auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), hash_id(), _headers(), identity(), _secrets() (+4 more)

### Community 73 - "daily_cash"
Cohesion: 0.11
Nodes (12): daily_cash(), panel_adx(), panel_atr(), run(), stats(), _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_cash_before_the_first_yield_is_not_back_filled() (+4 more)

### Community 74 - "test_catalyst_lab.py"
Cohesion: 0.33
Nodes (7): breadth(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_falling_knife_gets_no_reversal_credit(), test_stage_panel_matches_the_radar()

### Community 77 - "test_catalyst_lab.py"
Cohesion: 0.13
Nodes (11): prices(), all_tickers(), Play, radar(), stage(), stage_history(), stats(), Theme (+3 more)

### Community 78 - "alerts.py"
Cohesion: 0.14
Nodes (17): compose(), holding_exits(), new_topic(), portfolio_threat(), run(), send(), signal_lines(), threat_line() (+9 more)

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 80 - "describe"
Cohesion: 0.50
Nodes (3): describe(), expr(), cb()

### Community 81 - "scanner.py"
Cohesion: 0.10
Nodes (16): run_forecast(), breakout_tab(), leader_dip_tab(), load_scan(), log_prices(), log_signals(), market_close(), ratings_tab() (+8 more)

### Community 82 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 85 - "test_store.py"
Cohesion: 0.13
Nodes (16): Identity, load(), _local_path(), _read_file(), save(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises() (+8 more)

### Community 86 - "Voice commands and screenshot import"
Cohesion: 0.50
Nodes (3): "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import

### Community 90 - "streamlit"
Cohesion: 0.11
Nodes (31): backtest_summary(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_signals(), notes_view() (+23 more)

### Community 92 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 93 - "numpy"
Cohesion: 0.08
Nodes (25): bs_price(), crash_odds(), features_from_fits(), fit_error(), forward_record(), implied_vol(), load(), load_csv() (+17 more)

### Community 98 - "fakes.py"
Cohesion: 0.14
Nodes (18): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+10 more)

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation`, `Strategy Returns Research Data`, `Valuation Lab (DCF, Reverse DCF, Monte Carlo DCF)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 804 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `publish()` connect `frontier_build.py` to `json`, `neuro_lab.py`, `neat_core.py`, `pandas`, `edge_lab.py`, `Day`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **What connects `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Valuation & Quality Scores` be split into smaller, more focused modules?**
  _Cohesion score 0.0609009009009009 - nodes in this community are weakly interconnected._
- **Why does `first_nights_job()` connect `pathlib` to `Round-the-Clock Markets and Early News: What's Real (Round 2)`, `overnight_data.py`, `pandas`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `sec_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07908163265306123 - nodes in this community are weakly interconnected._
- **Why does `6. What to re-run later` connect `Round-the-Clock Markets and Early News: What's Real (Round 2)` to `pathlib`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `builder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1092436974789916 - nodes in this community are weakly interconnected._