# Graph Report - sharkfin  (2026-12-19)

## Corpus Check
- 91 files · ~218,554 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 69 file(s) not represented in the graph (top: .csv 66, (none) 1, .toml 1)

## Summary
- 2133 nodes · 5502 edges · 106 communities (90 shown, 16 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 154 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `046aedf3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Valuation & Quality Scores
- pickle
- sec_lab.py
- builder.py
- Top Performers Page
- forecasting.py
- test_voice_import.py
- neuro_lab.py
- breakout_rider.py
- catalysts_view
- day_night.py
- live.py
- DataFrame
- sentiment.py
- data.py
- test_app.py
- test_audit.py
- pathlib
- nq_regimes.py
- Neat
- sharkfin/portfolio.py
- jump_lab.py
- factors.py
- catalyst_lab.py
- steps
- growth_lab.py
- nq_gex_plays.py
- walkforward.py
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
- load
- Offline Test Design
- test_core.py
- backtest.py
- ui.py
- SharkFin audit, Dec 4 2026
- fit_merton
- Results
- frontier_build.py
- draw
- DataFrame
- neuro_lab.py
- strategy_lab.py
- edge_lab.py
- SharkFin App
- targets.py
- alpaca_bars
- run_confluences
- voice.py
- test_frontier.py
- follow_up
- main
- Series
- neat_core.py
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- store.py
- test_leaks.py
- test_catalyst_lab.py
- history
- br_backtest
- test_catalyst_lab.py
- alerts.py
- 2. How the Speculation Radar finds themes, and whether that works
- color
- scanner.py
- levels.py
- load
- ratings.py
- test_store.py
- Forecasts Page (Walk-forward Ensemble)
- sys
- OverlayTask
- TimingTask
- streamlit
- test_page_renders
- ping
- numpy
- kalshi_daily
- regime
- cut
- theme_turn
- fakes.py
- describe
- fda_study
- first_in
- opex_days
- load
- _NYSECalendar
- offline

## God Nodes (most connected - your core abstractions)
1. `Financials` - 39 edges
2. `ttl_cache()` - 38 edges
3. `_line()` - 28 edges
4. `catalysts_view()` - 25 edges
5. `build_tab()` - 25 edges
6. `main()` - 25 edges
7. `backtest()` - 23 edges
8. `_sw()` - 22 edges
9. `quality_metrics()` - 22 edges
10. `sp500_members()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `2. The live scan matches the backtest` --references--> `recent_miss()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/leader_dip.py
- `2. The live scan matches the backtest` --references--> `missed_recently()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/leader_dip.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (106 total, 16 thin omitted)

### Community 0 - "Valuation & Quality Scores"
Cohesion: 0.05
Nodes (33): core_long_checklist(), net_buyback_yield(), altman_z(), dcf(), DCFResult, default_growth(), fair_value_summary(), Financials (+25 more)

### Community 1 - "pickle"
Cohesion: 0.18
Nodes (11): _cached_panel(), _earnings_fresh(), _earnings_from_disk(), _earnings_to_disk(), _panel_file(), _panel_load(), _panel_save(), _patched() (+3 more)

### Community 2 - "sec_lab.py"
Cohesion: 0.08
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 3 - "builder.py"
Cohesion: 0.05
Nodes (50): market_beta(), C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value() (+42 more)

### Community 4 - "Top Performers Page"
Cohesion: 0.19
Nodes (11): Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Market Dashboard Page, Market Regime Light, SharkFin Ratings and Shark Score, Strategy Lab Page, Strategy Playbook Page (+3 more)

### Community 5 - "forecasting.py"
Cohesion: 0.07
Nodes (18): run_forecast(), ArimaModel, BayesianDrift, DampedTrendETS, ensemble_forecast(), fit_garch(), nll(), ForecastResult (+10 more)

### Community 7 - "neuro_lab.py"
Cohesion: 0.31
Nodes (3): market_features(), raw_features(), to_cube()

### Community 8 - "breakout_rider.py"
Cohesion: 0.12
Nodes (12): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+4 more)

### Community 9 - "catalysts_view"
Cohesion: 0.10
Nodes (18): stat(), tile(), catalysts_view(), _filings(), switch_strip(), card(), pct(), stage_pill() (+10 more)

### Community 10 - "day_night.py"
Cohesion: 0.11
Nodes (17): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+9 more)

### Community 11 - "live.py"
Cohesion: 0.11
Nodes (17): universe(), breakout_today(), dive_zone_latest(), dive_zone_misses(), dive_zone_walk_forward(), leader_dip_today(), market_inputs(), sector_map() (+9 more)

### Community 12 - "DataFrame"
Cohesion: 0.06
Nodes (31): today_view(), could_run_tab(), _col(), core_long_screen(), could_run(), earnings_beat_flag(), earnings_summary(), filing_change() (+23 more)

### Community 13 - "sentiment.py"
Cohesion: 0.13
Nodes (16): render(), _tone_line(), aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise() (+8 more)

### Community 14 - "data.py"
Cohesion: 0.09
Nodes (29): scan_data(), all_symbols(), analyst_data(), load(), earnings_histories(), earnings_history(), _edgar_filings(), financials() (+21 more)

### Community 15 - "test_app.py"
Cohesion: 0.23
Nodes (18): _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_playbook_every_view_and_scan(), test_research_target_and_entry_tab() (+10 more)

### Community 16 - "test_audit.py"
Cohesion: 0.15
Nodes (10): 2. The live scan matches the backtest, _bought_by(), _panel(), _scramble_after(), test_breakout_live_reading_matches_the_backtest_signal(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_dive_zone_backtest_is_blind_to_later_prices(), test_earnings_miss_check_is_blind_to_later_reports() (+2 more)

### Community 18 - "nq_regimes.py"
Cohesion: 0.10
Nodes (20): evaluate(), day_view(), _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix() (+12 more)

### Community 19 - "Neat"
Cohesion: 0.18
Nodes (6): genome_from_json(), Conn, Genome, Innovations, Neat, Node

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.14
Nodes (13): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+5 more)

### Community 21 - "jump_lab.py"
Cohesion: 0.17
Nodes (10): surface(), bs_price(), calibrate_surface(), resid(), safe(), implied_vol(), merton_iv(), merton_price() (+2 more)

### Community 22 - "factors.py"
Cohesion: 0.10
Nodes (22): backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical() (+14 more)

### Community 23 - "catalyst_lab.py"
Cohesion: 0.15
Nodes (18): beat_model(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_table(), _forward(), _hold_for() (+10 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 25 - "growth_lab.py"
Cohesion: 0.14
Nodes (18): bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer(), filters() (+10 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.15
Nodes (13): bs(), _call_wall_fade(), _days(), fly_trades(), value(), _neg_gamma_breakout(), _opex_fly(), _opex_magnet() (+5 more)

### Community 27 - "walkforward.py"
Cohesion: 0.12
Nodes (12): gate_grid(), Fold, folds(), grid(), _neighbours(), pick(), run(), sharpe() (+4 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.15
Nodes (25): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+17 more)

### Community 29 - "Day"
Cohesion: 0.17
Nodes (15): bollinger_fade(), bracket(), Day, day_long_only(), ema_cross_5m(), _ema_rows(), _filter(), gap_fade() (+7 more)

### Community 30 - "test_nq_lab.py"
Cohesion: 0.15
Nodes (13): test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day(), _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result(), test_day_trades_decide_each_bar_from_earlier_bars_only() (+5 more)

### Community 31 - "leader_dip.py"
Cohesion: 0.09
Nodes (24): dive_zone_status(), _align(), backtest(), drop_recent_misses(), latest(), market_on(), _members(), missed_recently() (+16 more)

### Community 32 - "run"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 33 - "indicators.py"
Cohesion: 0.12
Nodes (23): build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema(), macd() (+15 more)

### Community 34 - "pandas"
Cohesion: 0.25
Nodes (13): bundled_misses(), closes(), _earnings(), test_backtest_misses_only_remove_buys(), test_breakout_buy_ok_only_removes_trades(), test_drop_recent_misses_switches_off_only_those_signals(), test_earnings_frames_count_from_the_reaction_day(), test_missed_recently_uses_the_last_report_only() (+5 more)

### Community 35 - "assess"
Cohesion: 0.14
Nodes (14): portfolio_threat(), assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), Threat, _prices() (+6 more)

### Community 36 - "Sign-in and private portfolios: setup"
Cohesion: 0.18
Nodes (9): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Moving to your own domain later, Sign-in and private portfolios: setup, "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import (+1 more)

### Community 37 - "prefetch"
Cohesion: 0.13
Nodes (14): load_scan(), _copy(), _is_empty(), prefetch(), deco(), cached(), key_of(), load() (+6 more)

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
Cohesion: 0.14
Nodes (11): _bad(), _broken(), broken_columns(), build(), fill(), fill_close(), _from_alpaca(), load() (+3 more)

### Community 43 - "sharkfin/playbook.py"
Cohesion: 0.16
Nodes (14): best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix(), sleeve() (+6 more)

### Community 44 - "load"
Cohesion: 0.17
Nodes (5): atr(), fetch(), intraday_frames(), load(), trailing_pct()

### Community 47 - "test_core.py"
Cohesion: 0.08
Nodes (18): _intraday_ttl(), hurst_exponent(), _earn_table(), _panel(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_earnings_factors_use_only_past_reports(), test_failed_downloads_are_remembered_briefly_and_keep_the_last_good_answer() (+10 more)

### Community 48 - "backtest.py"
Cohesion: 0.31
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 49 - "ui.py"
Cohesion: 0.06
Nodes (35): Code, price_of(), choices(), account_box(), asset(), compact_frame(), disclaimer(), fetch_all() (+27 more)

### Community 50 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.18
Nodes (9): 1. Look-ahead: none found, 3. A cash-timing shortcut in the engine (fixed: see section 8), 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026 (+1 more)

### Community 51 - "fit_merton"
Cohesion: 0.12
Nodes (11): download(), merton_skew(), cumulant_functions(), fit_merton(), nll(), jump_features(), merton_logpdf(), merton_moments() (+3 more)

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 53 - "frontier_build.py"
Cohesion: 0.19
Nodes (8): evolve_all(), _genome(), genome_json(), original_s1(), original_s2(), publish(), tag_of(), load_px()

### Community 54 - "draw"
Cohesion: 0.23
Nodes (12): Animation Loop (30 fps throttle), draw(), finState(), horizon(), SharkFin Landing Sea Animation, lineAt(), moonX(), paintSky() (+4 more)

### Community 55 - "DataFrame"
Cohesion: 0.14
Nodes (11): factor_backtest(), download_ohlcv(), download_prices(), _fetch(), get(), _parse_spells(), point_in_time_ohlcv(), point_in_time_prices() (+3 more)

### Community 56 - "neuro_lab.py"
Cohesion: 0.23
Nodes (6): safe_fitness(), evolve(), _fit(), sharpe(), StatArbTask, stats_of()

### Community 57 - "strategy_lab.py"
Cohesion: 0.20
Nodes (12): _add(), build_tab(), _cat(), catalyst_tab(), condition_rows(), leader_dip_run(), _load(), _pct_cols() (+4 more)

### Community 58 - "edge_lab.py"
Cohesion: 0.13
Nodes (20): baseline_events(), _both(), main(), pit_sector(), publish_dive_zone(), radar_replay(), ranking_ic(), signals_now() (+12 more)

### Community 59 - "SharkFin App"
Cohesion: 0.19
Nodes (12): AI Analyst Research Note (Claude), Alpaca Market Data (read-only), News Page, Portfolio Page (Risk + Optimizer), Research & Valuation Page, SEC EDGAR Filings, SharkFin App, Stock Catalysts (+4 more)

### Community 60 - "targets.py"
Cohesion: 0.29
Nodes (4): entry_range(), _ok(), price_target(), rsi_pullback_price()

### Community 61 - "alpaca_bars"
Cohesion: 0.12
Nodes (10): alpaca_bars(), chunk(), alpaca_daily(), _alpaca_get(), alpaca_keys(), intraday_bars(), latest_trade(), market_status() (+2 more)

### Community 62 - "run_confluences"
Cohesion: 0.21
Nodes (8): breakout_confluences(), combos(), confluences(), earnings_frames(), run_confluences(), trade_buckets(), breakout(), tech_panel()

### Community 63 - "voice.py"
Cohesion: 0.14
Nodes (12): voice_box(), brief_text(), last2(), _clean(), Command, _component(), mic(), _num() (+4 more)

### Community 64 - "test_frontier.py"
Cohesion: 0.18
Nodes (8): fit_error(), merton_iv(), network_layout(), surface_grid(), test_crash_odds_rise_with_jump_risk(), test_frozen_champions_round_trip_through_json(), test_no_jumps_gives_a_flat_black_scholes_surface(), test_vectorised_merton_matches_the_research_pricer()

### Community 66 - "main"
Cohesion: 0.15
Nodes (10): catalogue(), main(), move_vs_implied(), deflated_sharpe(), first_usable(), _folds_beating_cash(), main(), run_one() (+2 more)

### Community 67 - "Series"
Cohesion: 0.17
Nodes (6): known(), night_returns(), overnight_hold(), rotation(), evaluate(), swing_returns()

### Community 68 - "neat_core.py"
Cohesion: 0.24
Nodes (5): activate(), Config, topo_order(), visit(), test_neat_learns_a_product_rule_and_stays_acyclic()

### Community 69 - "json"
Cohesion: 0.25
Nodes (5): api_key(), available(), _default(), stream_answer(), stream_report()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.16
Nodes (9): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), test_claude_reply_is_cleaned(), test_oversized_image_refused_before_decoding() (+1 more)

### Community 72 - "store.py"
Cohesion: 0.17
Nodes (13): auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), hash_id(), _headers(), _read_file(), _secrets() (+5 more)

### Community 73 - "test_leaks.py"
Cohesion: 0.15
Nodes (9): daily_cash(), run(), offline(), _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_cash_before_the_first_yield_is_not_back_filled(), test_limit_fill_and_target_on_the_same_bar_do_not_both_count(), test_negative_shifts_are_only_trade_outcomes() (+1 more)

### Community 74 - "test_catalyst_lab.py"
Cohesion: 0.33
Nodes (7): breadth(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_falling_knife_gets_no_reversal_credit(), test_stage_panel_matches_the_radar()

### Community 75 - "history"
Cohesion: 0.22
Nodes (5): lab_walk_forward(), history(), market_history(), _naive(), risk_free_rate()

### Community 76 - "br_backtest"
Cohesion: 0.22
Nodes (5): br_backtest(), last_years(), tbill_yields(), ttm(), yahoo_period()

### Community 77 - "test_catalyst_lab.py"
Cohesion: 0.13
Nodes (11): prices(), all_tickers(), Play, radar(), stage(), stage_history(), stats(), Theme (+3 more)

### Community 78 - "alerts.py"
Cohesion: 0.13
Nodes (17): compose(), holding_exits(), new_topic(), run(), send(), signal_lines(), threat_line(), todays_signals() (+9 more)

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 80 - "color"
Cohesion: 0.33
Nodes (4): overview(), color(), day_color(), _template()

### Community 81 - "scanner.py"
Cohesion: 0.19
Nodes (13): breakout_tab(), get_universe(), leader_dip_tab(), log_prices(), log_signals(), market_close(), ratings_tab(), rule_signals() (+5 more)

### Community 82 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 83 - "load"
Cohesion: 0.22
Nodes (5): sp500_ever(), download(), get(), load(), carry_forward()

### Community 84 - "ratings.py"
Cohesion: 0.11
Nodes (14): peer_table(), stock_ratings(), zone_study(), _blend(), price_components(), ratings(), score_list(), sector_context() (+6 more)

### Community 85 - "test_store.py"
Cohesion: 0.13
Nodes (15): Identity, load(), _local_path(), save(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises(), test_cloud_round_trip() (+7 more)

### Community 86 - "Forecasts Page (Walk-forward Ensemble)"
Cohesion: 0.29
Nodes (4): Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation, anthropic dependency (optional AI analyst), statsmodels / scipy dependencies

### Community 87 - "sys"
Cohesion: 0.38
Nodes (3): make_ohlcv(), ohlcv(), price_panel()

### Community 90 - "streamlit"
Cohesion: 0.15
Nodes (23): backtest_summary(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_backtest() (+15 more)

### Community 92 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 93 - "numpy"
Cohesion: 0.11
Nodes (16): bs_price(), crash_odds(), features_from_fits(), forward_record(), implied_vol(), load(), load_csv(), market_inputs() (+8 more)

### Community 95 - "regime"
Cohesion: 0.50
Nodes (3): _band(), regime(), test_regime_band_and_switch()

### Community 98 - "fakes.py"
Cohesion: 0.15
Nodes (18): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+10 more)

### Community 99 - "describe"
Cohesion: 0.50
Nodes (3): describe(), expr(), cb()

### Community 102 - "opex_days"
Cohesion: 0.43
Nodes (3): opex_days(), opex_week(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation`, `Strategy Returns Research Data`, `Valuation Lab (DCF, Reverse DCF, Monte Carlo DCF)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 742 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Code` connect `ui.py` to `Sign-in and private portfolios: setup`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Financials` (e.g. with `financials()` and `quarterly_financials()`) actually correct?**
  _`Financials` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Valuation & Quality Scores` be split into smaller, more focused modules?**
  _Cohesion score 0.05401234567901234 - nodes in this community are weakly interconnected._
- **Why does `Sign-in and private portfolios: setup` connect `Sign-in and private portfolios: setup` to `ui.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Should `sec_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08156028368794327 - nodes in this community are weakly interconnected._
- **Why does `SharkFin README` connect `Sign-in and private portfolios: setup` to `Forecasts Page (Walk-forward Ensemble)`, `SharkFin App`, `Phone alerts (free, through ntfy)`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._