# Graph Report - SharkFin  (2026-12-27)

## Corpus Check
- 130 files · ~234,172 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 96 file(s) not represented in the graph (top: .csv 93, (none) 1, .toml 1)
- WARNING: 96 of 241 files seen (40%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2765 nodes · 7192 edges · 119 communities (110 shown, 9 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 210 edges (avg confidence: 0.86)
- Token cost: 156,881 input · 0 output

## Graph Freshness
- Built from commit: `8e352c2e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Financials
- pathlib
- forecasting.py
- overnight_lab.py
- allhours_lab.py
- sec_lab.py
- edge_lab.py
- ui.py
- nq_lab.py
- moonshot_lab.py
- frontier.py
- builder.py
- data.py
- ttl_cache
- merton_bs_check.py
- live.py
- indicators.py
- sharpe_lab.py
- alerts.py
- factors.py
- jump_lab.py
- DataFrame
- day_night.py
- nq_regimes.py
- catalyst_lab.py
- growth_lab.py
- test_core.py
- sharkfin/portfolio.py
- options_lab.py
- streamlit
- ratings.py
- steps
- sharkfin/playbook.py
- tests.yml
- numpy
- catalysts_view
- store.py
- bs_price
- test_store.py
- pandas
- 3. Results
- nq_gex_plays.py
- walkforward.py
- test_app.py
- Sign-in and private portfolios: setup
- neuro_lab.py
- load
- swing_options_lab.py
- fakes.py
- leader_dip.py
- sentiment.py
- Round-the-Clock Markets and Early News: What's Real (Round 2)
- vault.py
- publish
- breakout_rider.py
- assess
- download_prices
- sharkfin/speculation.py
- swing_engine.py
- re
- neat_core.py
- risk.py
- strategy_lab.py
- math
- today_view
- options_model.py
- test_nq_lab.py
- ping
- infos
- jumps.py
- events.py
- test_audit.py
- NQ strategy lab: results (October 2026)
- sp500_table
- DataFrame
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- ai.py
- Do Merton and Black-Scholes help with anything real?
- drivers.py
- 2. How the Speculation Radar finds themes, and whether that works
- backtest
- screenshot_import.py
- levels.py
- The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)
- test_voice_import.py
- Options for swing trades: strong plays, hedges and news (Nov 2026)
- test_catalyst_lab.py
- sharkfin/__init__.py
- frontier_build.py
- Results
- targets.py
- cached
- dataclasses
- SharkFin audit, Dec 4 2026
- Product decisions (Dec 23 2026)
- sys
- tracking.py
- test_leaks.py
- day_view
- Moonshot lab: deep-tech plays graded on the last 1-3 years (Dec 2026)
- color
- h
- options_triggers.py
- forecast_log.py
- load
- OverlayTask
- _yahoo_session
- Strategy check, Dec 19 2026
- kalshi_daily
- crash_odds
- _intraday_ttl
- walk_forward
- .mcp.json
- theme_turn
- test_prefetch_skips_cached_reports_progress_and_stops_on_interrupt
- load
- CLAUDE.md

## God Nodes (most connected - your core abstractions)
1. `ttl_cache()` - 50 edges
2. `Financials` - 36 edges
3. `build_tab()` - 28 edges
4. `_line()` - 28 edges
5. `catalysts_view()` - 26 edges
6. `main()` - 25 edges
7. `history()` - 24 edges
8. `download_prices()` - 23 edges
9. `backtest()` - 23 edges
10. `bs_price()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `6. What to re-run later` --references--> `first_nights_job()`  [INFERRED]
  docs/ALL_HOURS_LAB.md → research/allhours_data.py
- `7. What to re-run later` --references--> `spread_job()`  [INFERRED]
  docs/OVERNIGHT_LAB.md → research/overnight_data.py
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py

## Import Cycles
- 2-file cycle: `sharkfin/data.py -> sharkfin/vault.py -> sharkfin/data.py`

## Communities (119 total, 9 thin omitted)

### Community 0 - "Financials"
Cohesion: 0.06
Nodes (28): _col(), core_long_checklist(), core_long_screen(), earnings_beat_flag(), earnings_summary(), filing_change(), insider_summary(), net_buyback_yield() (+20 more)

### Community 1 - "pathlib"
Cohesion: 0.06
Nodes (31): reload_changed_sharkfin(), crypto_bars(), earnings_dates(), event_windows(), one(), fetch(), earn_bars(), first_nights_job() (+23 more)

### Community 2 - "forecasting.py"
Cohesion: 0.06
Nodes (25): ArimaModel, BayesianDrift, DampedTrendETS, earnings_drift(), ensemble_forecast(), event_jumps(), event_steps(), fit_garch() (+17 more)

### Community 3 - "overnight_lab.py"
Cohesion: 0.09
Nodes (29): boats_night(), classify(), decomposition(), earnings_paths(), earnings_table(), _hour_vwap(), lead_lag(), _load() (+21 more)

### Community 4 - "allhours_lab.py"
Cohesion: 0.10
Nodes (28): ann_stats(), btc_at(), btc_open_gap(), chip_overnight(), crypto_closes(), crypto_day_night_by_year(), crypto_hour_rule(), crypto_hour_stability() (+20 more)

### Community 5 - "sec_lab.py"
Cohesion: 0.08
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 6 - "edge_lab.py"
Cohesion: 0.10
Nodes (26): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), earnings_frames(), main(), publish_dive_zone() (+18 more)

### Community 7 - "ui.py"
Cohesion: 0.07
Nodes (28): Code, price_of(), hash_id(), identity(), account_box(), alerts_box(), asset(), disclaimer() (+20 more)

### Community 8 - "nq_lab.py"
Cohesion: 0.11
Nodes (31): atr(), buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized() (+23 more)

### Community 9 - "moonshot_lab.py"
Cohesion: 0.11
Nodes (26): above_200(), app_universe(), basket(), breakout_rider(), by_year(), download(), ema_trend(), equal_weight() (+18 more)

### Community 10 - "frontier.py"
Cohesion: 0.08
Nodes (24): bs_price(), features_from_fits(), fit_error(), forward_record(), genome_from_json(), implied_vol(), load(), load_csv() (+16 more)

### Community 11 - "builder.py"
Cohesion: 0.09
Nodes (28): C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value(), Indicator (+20 more)

### Community 12 - "data.py"
Cohesion: 0.09
Nodes (23): html_to_text(), _cached_panel(), _call_file(), _call_load(), _call_save(), _cloud_load(), _cloud_save(), _cloud_sign() (+15 more)

### Community 13 - "ttl_cache"
Cohesion: 0.10
Nodes (23): run_forecast(), alpaca_daily(), analyst_data(), load(), earnings_history(), financials(), history(), industry_members() (+15 more)

### Community 14 - "merton_bs_check.py"
Cohesion: 0.12
Nodes (23): approx_dividend(), breakout_real(), daily_option_bars(), gate_study(), gated(), jump_share(), main(), maxdd() (+15 more)

### Community 15 - "live.py"
Cohesion: 0.09
Nodes (20): todays_signals(), earnings_histories(), prefetch(), breakout_today(), dive_zone_latest(), dive_zone_misses(), dive_zone_walk_forward(), leader_dip_today() (+12 more)

### Community 16 - "indicators.py"
Cohesion: 0.12
Nodes (23): build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema(), macd() (+15 more)

### Community 17 - "sharpe_lab.py"
Cohesion: 0.11
Nodes (22): both(), cost_of(), fear_day_long(), _hold(), ibs_basket(), inverse_vol_blend(), load(), main() (+14 more)

### Community 18 - "alerts.py"
Cohesion: 0.09
Nodes (23): compose(), holding_exits(), latest_shark_month(), new_topic(), run(), send(), shark_line(), signal_lines() (+15 more)

### Community 19 - "factors.py"
Cohesion: 0.10
Nodes (23): backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical() (+15 more)

### Community 20 - "jump_lab.py"
Cohesion: 0.09
Nodes (19): download(), surface(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions(), implied_vol() (+11 more)

### Community 21 - "DataFrame"
Cohesion: 0.07
Nodes (21): alpaca_bars(), chunk(), _alpaca_get(), alpaca_keys(), _earnings_fresh(), _earnings_from_disk(), _earnings_to_disk(), important_filings() (+13 more)

### Community 22 - "day_night.py"
Cohesion: 0.11
Nodes (18): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+10 more)

### Community 23 - "nq_regimes.py"
Cohesion: 0.11
Nodes (18): _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix(), day_router(), fear_bounce() (+10 more)

### Community 24 - "catalyst_lab.py"
Cohesion: 0.13
Nodes (19): beat_model(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table(), _forward() (+11 more)

### Community 25 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 26 - "test_core.py"
Cohesion: 0.06
Nodes (21): hurst_exponent(), follow_up(), _earn_table(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_core_long_screen_filters_value_traps(), test_drawdown_simple(), test_earnings_beat_flag() (+13 more)

### Community 27 - "sharkfin/portfolio.py"
Cohesion: 0.12
Nodes (16): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), exposure_warnings(), hrp(), max_sharpe(), min_variance() (+8 more)

### Community 28 - "options_lab.py"
Cohesion: 0.13
Nodes (18): fit_smile(), smile_iv(), stock_bars(), build_days(), context(), day_snapshot(), grade(), iron_condor() (+10 more)

### Community 29 - "streamlit"
Cohesion: 0.18
Nodes (22): backtest_summary(), best_line(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table() (+14 more)

### Community 30 - "ratings.py"
Cohesion: 0.11
Nodes (15): get_universe(), rated(), scan(), sector_ratings(), _blend(), price_components(), ratings(), sec_quality() (+7 more)

### Community 31 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 32 - "sharkfin/playbook.py"
Cohesion: 0.13
Nodes (17): best_weights(), best_year(), correlations(), drawdowns(), _grid(), growth(), health(), load() (+9 more)

### Community 33 - "tests.yml"
Cohesion: 0.07
Nodes (29): concurrency, cancel-in-progress, group, if, runs-on, steps, timeout-minutes, jobs (+21 more)

### Community 34 - "numpy"
Cohesion: 0.17
Nodes (17): bollinger_fade(), bracket(), Day, _day(), day_long_only(), ema_cross_5m(), _ema_rows(), _filter() (+9 more)

### Community 35 - "catalysts_view"
Cohesion: 0.10
Nodes (20): catalysts_view(), _filings(), render(), report_change(), _tone_line(), compact_frame(), esc(), _finite() (+12 more)

### Community 36 - "store.py"
Cohesion: 0.14
Nodes (17): record(), app_load(), app_save(), auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), creator_emails() (+9 more)

### Community 37 - "bs_price"
Cohesion: 0.12
Nodes (12): bs_price(), implied_vol(), Surface, _at(), drift_call(), event_rows(), grade(), _leg() (+4 more)

### Community 38 - "test_store.py"
Cohesion: 0.12
Nodes (16): Identity, is_creator(), load(), test_creator_only_for_listed_emails(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises(), test_cloud_round_trip() (+8 more)

### Community 39 - "pandas"
Cohesion: 0.15
Nodes (20): tile(), pit_sector(), bundled_misses(), _bars(), test_btc_at_uses_closed_hourly_bars(), test_changing_later_prices_does_not_change_the_signal(), test_entry_is_at_or_after_signal_time(), test_price_at_uses_only_bars_that_ended() (+12 more)

### Community 40 - "3. Results"
Cohesion: 0.07
Nodes (26): 1. What actually changes on Sunday Dec 6, 23-Hour Trading: Where the Edges Are (and Where They Aren't), 2. Data and the honesty rules, 3.10 S&P 500 "overnight winners" keep winning overnight, 3.11 Leveraged ETFs at night, 3.1 Nights carry the market (daily, 1993-2026), 3.2 Where inside the night the money is made (hourly, 2016-2026), 3.3 Can you harvest it? (+18 more)

### Community 41 - "nq_gex_plays.py"
Cohesion: 0.14
Nodes (17): bs(), _call_wall_fade(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied() (+9 more)

### Community 42 - "walkforward.py"
Cohesion: 0.11
Nodes (13): gate_grid(), _day(), Fold, folds(), grid(), _neighbours(), pick(), run() (+5 more)

### Community 43 - "test_app.py"
Cohesion: 0.15
Nodes (19): offline(), _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_page_renders() (+11 more)

### Community 44 - "Sign-in and private portfolios: setup"
Cohesion: 0.08
Nodes (21): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level, 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes) (+13 more)

### Community 45 - "neuro_lab.py"
Cohesion: 0.14
Nodes (7): market_features(), raw_features(), sharpe(), StatArbTask, stats_of(), TimingTask, to_cube()

### Community 46 - "load"
Cohesion: 0.09
Nodes (12): deflated_sharpe(), fetch(), first_usable(), _folds_beating_cash(), intraday_frames(), load(), main(), rotation() (+4 more)

### Community 47 - "swing_options_lab.py"
Cohesion: 0.14
Nodes (13): breakout_calls(), classify(), folder_daily(), hedge_study(), hold_return(), load(), main(), pair_signals() (+5 more)

### Community 48 - "fakes.py"
Cohesion: 0.14
Nodes (18): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+10 more)

### Community 49 - "leader_dip.py"
Cohesion: 0.17
Nodes (12): dive_zone_status(), _align(), _band(), latest(), market_on(), percentile_against(), quality_points(), regime() (+4 more)

### Community 50 - "sentiment.py"
Cohesion: 0.14
Nodes (13): aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise(), label(), rank_articles() (+5 more)

### Community 51 - "Round-the-Clock Markets and Early News: What's Real (Round 2)"
Cohesion: 0.08
Nodes (23): 1. Is 23-hour stock trading actually changing anything?, 2.1 Crypto, the market that never closes (BTC and ETH hourly, 2021 to Dec 2026), 2.2 Bitcoin ETF and crypto stocks: hold them at night, not in the day, 2.3 Does the crypto-stock open price bitcoin's night correctly?, 2.4 Bitcoin ETF vs bitcoin on Blue Ocean at night (Sep 2024 to Dec 2026), 2.5 Overseas chip results while the US sleeps (ASML ~1 am ET, TSMC ~2 am ET, 2021-2026), 2.6 After-hours earnings, out of sample, 2. New round-the-clock strategy tests (+15 more)

### Community 52 - "vault.py"
Cohesion: 0.14
Nodes (10): _bad(), _broken(), broken_columns(), build(), fill(), fill_close(), _from_alpaca(), load() (+2 more)

### Community 53 - "publish"
Cohesion: 0.15
Nodes (9): publish(), Config, Innovations, Neat, safe_fitness(), evolve(), _fit(), load_px() (+1 more)

### Community 54 - "breakout_rider.py"
Cohesion: 0.16
Nodes (12): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+4 more)

### Community 55 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 56 - "download_prices"
Cohesion: 0.09
Nodes (9): _mood(), load_scan(), scan_data(), portfolio_threat(), download_prices(), _fetch(), get(), _naive() (+1 more)

### Community 57 - "sharkfin/speculation.py"
Cohesion: 0.12
Nodes (13): prices(), all_tickers(), Play, radar(), stage(), stage_history(), stats(), Theme (+5 more)

### Community 58 - "swing_engine.py"
Cohesion: 0.11
Nodes (9): 3. A cash-timing shortcut in the engine (fixed: see section 8), daily_cash(), panel_adx(), panel_atr(), run(), stats(), test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day() (+1 more)

### Community 59 - "re"
Cohesion: 0.14
Nodes (13): clean_text(), voice_box(), brief_text(), last2(), _clean(), Command, _component(), mic() (+5 more)

### Community 60 - "neat_core.py"
Cohesion: 0.14
Nodes (10): genome_json(), activate(), Conn, describe(), expr(), Genome, Node, topo_order() (+2 more)

### Community 61 - "risk.py"
Cohesion: 0.19
Nodes (14): annualized_return(), annualized_vol(), beta_alpha(), blume_adjusted_beta(), calmar_ratio(), cornish_fisher_var(), drawdown_series(), historical_cvar() (+6 more)

### Community 62 - "strategy_lab.py"
Cohesion: 0.15
Nodes (12): _add(), basket_card(), build_tab(), condition_rows(), lab_walk_forward(), leader_dip_run(), _load(), multi_run() (+4 more)

### Community 63 - "math"
Cohesion: 0.17
Nodes (11): fit_merton(), nll(), merton_logpdf(), merton_cdf(), mood_frame(), mood_study(), normal_cdf(), series() (+3 more)

### Community 64 - "today_view"
Cohesion: 0.17
Nodes (10): stat(), today_view(), breadth(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret() (+2 more)

### Community 65 - "options_model.py"
Cohesion: 0.17
Nodes (9): bs_delta(), calibrate(), check_fit(), fit_real_smiles(), main(), model_iv(), run(), stats() (+1 more)

### Community 66 - "test_nq_lab.py"
Cohesion: 0.18
Nodes (12): cut(), _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result(), test_day_trades_decide_each_bar_from_earlier_bars_only(), test_gex_plays_decide_from_earlier_bars_only() (+4 more)

### Community 67 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 68 - "infos"
Cohesion: 0.15
Nodes (11): index_panel(), market_beta(), peer_table(), sector_view(), shock_profile(), _shock_profile(), stock_ratings(), zone_study() (+3 more)

### Community 69 - "jumps.py"
Cohesion: 0.17
Nodes (8): bell_cdf(), cdf(), fair_vol(), fit(), market_mood(), mood_label(), shock_profile(), test_app_shock_profile_and_mood_are_sane()

### Community 70 - "events.py"
Cohesion: 0.14
Nodes (8): fda_jumps(), fda_move(), news_day_size(), pdufa_dates(), recent(), size_bucket(), tag(), test_events_tagging_and_fda()

### Community 71 - "test_audit.py"
Cohesion: 0.15
Nodes (9): _bought_by(), _panel(), _scramble_after(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_broken_price_feeds_are_dropped_but_real_crashes_are_kept(), test_dive_zone_backtest_is_blind_to_later_prices(), test_earnings_miss_check_is_blind_to_later_reports(), test_every_signal_is_the_same_with_the_future_cut_off() (+1 more)

### Community 72 - "NQ strategy lab: results (October 2026)"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 73 - "sp500_table"
Cohesion: 0.15
Nodes (11): br_backtest(), all_symbols(), download_ohlcv(), last_years(), nasdaq100(), search(), sp500_table(), universe() (+3 more)

### Community 74 - "DataFrame"
Cohesion: 0.17
Nodes (8): 2. The live scan matches the backtest, drop_recent_misses(), missed_recently(), misses_from_histories(), recent_miss(), report_days(), sector_returns(), test_missed_recently_covers_the_same_sessions_as_the_backtest()

### Community 75 - "Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)"
Cohesion: 0.12
Nodes (16): 1. The NEAT engine (`research/neat_core.py`), 2. What evolution found, 3. Merton jump-diffusion (`research/jump_lab.py`), A+ and B+: with VIX term structure and jump features as inputs, A. ETF timing from raw bars: no edge, B. Stock stat-arb from raw bars: no better than noise, C. Evolved exposure overlay for Dive Zone and Breakout Rider: failed, Code and files (+8 more)

### Community 76 - "ai.py"
Cohesion: 0.17
Nodes (8): api_key(), available(), _default(), rules_from_text(), _rules_schema(), stream_answer(), stream_report(), to_strategy()

### Community 77 - "Do Merton and Black-Scholes help with anything real?"
Cohesion: 0.12
Nodes (15): 1. The Merton "jump-share gate", graded on data it never saw, 2. Is Merton's "fair volatility" a better risk forecast?, 3. Timing option selling with the volatility premium, 4. Real SPY option prices (Alpaca, Feb 2024 - Dec 2026), 5. Breakout Rider with real 8-month calls, A. Tail-risk meter: does Merton predict bad days better than a bell curve?, B. Stock "shock profile": forecasting next year's -5% days, C. Market mood and confluence (+7 more)

### Community 78 - "drivers.py"
Cohesion: 0.21
Nodes (7): drivers(), earnings_record(), estimate_trend(), _naive(), _num(), _tone(), test_drivers_earnings_record_and_estimates()

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 80 - "backtest"
Cohesion: 0.17
Nodes (10): _market_gap(), backtest(), _members(), plus_frames(), signal_frames(), carry_forward(), _panel(), test_leader_dip_backtest_fills_limits_and_exits() (+2 more)

### Community 81 - "screenshot_import.py"
Cohesion: 0.21
Nodes (7): claude_positions(), clean_rows(), _json_array(), parse_positions(), _to_float(), test_claude_reply_is_cleaned(), test_parse_positions_one_line_and_two_line_layouts()

### Community 82 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 83 - "The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)"
Cohesion: 0.15
Nodes (12): 1. Stocks and ETFs: nothing reaches 2, 2. Black-Scholes and the implied-vol surface, 3. Twenty years of S&P premium selling (model, checked above), 4. Same-day (0DTE) QQQ and SPY: the one near-2 result, 5. Earnings options (821 real reports, 77 stocks), 6. Our own signals, traded with options (real prices, 2024-2026), Data, Files (+4 more)

### Community 84 - "test_voice_import.py"
Cohesion: 0.15
Nodes (4): ocr_text(), offline(), test_oversized_image_refused_before_decoding(), test_parse()

### Community 85 - "Options for swing trades: strong plays, hedges and news (Nov 2026)"
Cohesion: 0.17
Nodes (11): 1. Breakout Rider with calls: the "strong play" version, 2. After a big news day, sell a put instead of buying, 3. Hedges: when they're worth it, Files, Follow-up: how often the two app strategies trade, and what options and hedges do to them, How often they trade (2006-2026 backtests), If you only want a couple of things to watch, Options for swing trades: strong plays, hedges and news (Nov 2026) (+3 more)

### Community 86 - "test_catalyst_lab.py"
Cohesion: 0.24
Nodes (8): breadth(), first_in(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_first_in_takes_one_entry_per_episode(), test_stage_panel_matches_the_radar()

### Community 87 - "sharkfin/__init__.py"
Cohesion: 0.18
Nodes (3): pct(), stage_pill(), updown()

### Community 88 - "frontier_build.py"
Cohesion: 0.24
Nodes (5): evolve_all(), _genome(), original_s1(), original_s2(), tag_of()

### Community 89 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 90 - "targets.py"
Cohesion: 0.27
Nodes (5): entry_range(), _ok(), price_target(), rsi_pullback_price(), test_price_target_is_the_analyst_consensus()

### Community 91 - "cached"
Cohesion: 0.38
Nodes (9): _copy(), _is_empty(), deco(), cached(), from_disk(), key_of(), load(), wrapper() (+1 more)

### Community 92 - "dataclasses"
Cohesion: 0.31
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 93 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.20
Nodes (8): 1. Look-ahead: none found, 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026, test_theme_basket_keeps_a_foreign_listing_return_across_holidays()

### Community 94 - "Product decisions (Dec 23 2026)"
Cohesion: 0.20
Nodes (9): Data and platform, Design and process, Forecasts, Market Dashboard, Product decisions (Dec 23 2026), Research (was Research and Valuation), Strategy Lab, News, Radar, Portfolio, Alerts, Strategy Playbook and backtesting (+1 more)

### Community 95 - "sys"
Cohesion: 0.24
Nodes (6): main(), add(), hedge_series(), overlay(), ret_over(), stats()

### Community 96 - "tracking.py"
Cohesion: 0.24
Nodes (3): history(), performance(), record()

### Community 97 - "test_leaks.py"
Cohesion: 0.24
Nodes (7): offline(), _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_limit_fill_and_target_on_the_same_bar_do_not_both_count(), test_members_only_trade_while_in_the_index(), test_negative_shifts_are_only_trade_outcomes(), test_nothing_is_back_filled()

### Community 98 - "day_view"
Cohesion: 0.31
Nodes (5): opex_days(), opex_week(), evaluate(), day_view(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

### Community 99 - "Moonshot lab: deep-tech plays graded on the last 1-3 years (Dec 2026)"
Cohesion: 0.25
Nodes (7): App change in this PR, Moonshot lab: deep-tech plays graded on the last 1-3 years (Dec 2026), On Disney and the other non-tech names, Results (last 1 / 2 / 3 years to Dec 24 2026, yearly rates), The catches, What I'd actually do, What was tested

### Community 100 - "color"
Cohesion: 0.25
Nodes (4): color(), day_color(), mode(), _template()

### Community 101 - "h"
Cohesion: 0.29
Nodes (4): switch_strip(), checklist(), h(), threat_banner()

### Community 102 - "options_triggers.py"
Cohesion: 0.43
Nodes (3): main(), replay(), summary()

### Community 104 - "load"
Cohesion: 0.33
Nodes (3): download(), get(), load()

### Community 106 - "_yahoo_session"
Cohesion: 0.33
Nodes (3): _renew_yahoo_token(), _yahoo_session(), _yahoo_token()

### Community 107 - "Strategy check, Dec 19 2026"
Cohesion: 0.40
Nodes (4): Breakout Rider without hindsight, Fresh data, Strategy check, Dec 19 2026, Twelve ideas, rules fixed before seeing results

### Community 109 - "crash_odds"
Cohesion: 0.40
Nodes (3): crash_odds(), return_density(), test_crash_odds_rise_with_jump_risk()

### Community 110 - "_intraday_ttl"
Cohesion: 0.40
Nodes (3): _intraday_ttl(), test_intraday_cache_is_short_while_the_market_is_open(), f()

### Community 111 - "walk_forward"
Cohesion: 0.40
Nodes (3): walk_forward(), evaluate(), _with_benchmarks()

### Community 112 - ".mcp.json"
Cohesion: 0.50
Nodes (3): alphavantage, context7, firecrawl

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `spread_job()` connect `pathlib` to `pandas`, `3. Results`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `Financials` be split into smaller, more focused modules?**
  _Cohesion score 0.061052631578947365 - nodes in this community are weakly interconnected._
- **Why does `7. What to re-run later` connect `3. Results` to `pathlib`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.05754527162977867 - nodes in this community are weakly interconnected._
- **Should `forecasting.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05654761904761905 - nodes in this community are weakly interconnected._
- **Should `overnight_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08563134978229318 - nodes in this community are weakly interconnected._
- **Should `allhours_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10122448979591837 - nodes in this community are weakly interconnected._