# Graph Report - sharkfin  (2026-12-23)

## Corpus Check
- 91 files · ~216,214 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 71 file(s) not represented in the graph (top: .csv 68, (none) 1, .toml 1)

## Summary
- 2135 nodes · 5441 edges · 100 communities (94 shown, 6 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 164 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d83824c5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Financials
- pickle
- sec_lab.py
- builder.py
- Top Performers Page
- forecasting.py
- risk.py
- alerts.py
- breakout_rider.py
- sharkfin/__init__.py
- day_night.py
- live.py
- catalysts.py
- sentiment.py
- data.py
- test_app.py
- ui.py
- pathlib
- nq_regimes.py
- neat_core.py
- sharkfin/portfolio.py
- math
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
- cached
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- drivers.py
- MCP Servers
- Current Logo
- vault.py
- sharkfin/playbook.py
- load
- Offline Test Design
- test_core.py
- store.py
- _load
- SharkFin audit, Dec 4 2026
- test_audit.py
- Results
- neuro_lab.py
- draw
- download_ohlcv
- math
- strategy_lab.py
- edge_lab.py
- SharkFin App
- targets.py
- alpaca_bars
- today_view
- voice.py
- backtest
- research.py
- test_leaks.py
- run_command
- frontier_build.py
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- test_alerts.py
- swing_engine.py
- neat_core.py
- data.py
- test_voice_import.py
- test_catalyst_lab.py
- raw_features
- 2. How the Speculation Radar finds themes, and whether that works
- valuation.py
- scanner.py
- starting_fcf
- load
- ratings.py
- Identity
- Forecasts Page (Walk-forward Ensemble)
- OverlayTask
- opex_days
- TimingTask
- streamlit
- Strategy check, Dec 19 2026
- ping
- numpy
- run_one
- _filings
- _intraday_ttl
- walk_forward
- fakes.py
- describe

## God Nodes (most connected - your core abstractions)
1. `ttl_cache()` - 49 edges
2. `Financials` - 39 edges
3. `_line()` - 28 edges
4. `catalysts_view()` - 25 edges
5. `main()` - 25 edges
6. `build_tab()` - 23 edges
7. `backtest()` - 23 edges
8. `_sw()` - 22 edges
9. `quality_metrics()` - 22 edges
10. `Identity` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `2. The live scan matches the backtest` --references--> `missed_recently()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/leader_dip.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `Code` --references--> `init_state()`  [INFERRED]
  docs/SIGN_IN_SETUP.md → sharkfin/ui.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (100 total, 6 thin omitted)

### Community 0 - "Financials"
Cohesion: 0.15
Nodes (8): altman_z(), Financials, _line(), piotroski_f_score(), quality_metrics(), ScoreResult, _statements(), test_piotroski_and_altman()

### Community 1 - "pickle"
Cohesion: 0.10
Nodes (19): run_forecast(), _cached_panel(), _call_file(), _call_load(), _call_save(), code_version(), _earnings_fresh(), _earnings_from_disk() (+11 more)

### Community 2 - "sec_lab.py"
Cohesion: 0.08
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 3 - "builder.py"
Cohesion: 0.10
Nodes (26): _load(), C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value() (+18 more)

### Community 4 - "Top Performers Page"
Cohesion: 0.19
Nodes (11): Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Market Dashboard Page, Market Regime Light, SharkFin Ratings and Shark Score, Strategy Lab Page, Strategy Playbook Page (+3 more)

### Community 5 - "forecasting.py"
Cohesion: 0.06
Nodes (22): ArimaModel, BayesianDrift, DampedTrendETS, earnings_drift(), ensemble_forecast(), event_jumps(), event_steps(), fit_garch() (+14 more)

### Community 6 - "risk.py"
Cohesion: 0.21
Nodes (13): annualized_return(), annualized_vol(), beta_alpha(), calmar_ratio(), cornish_fisher_var(), drawdown_series(), historical_cvar(), historical_var() (+5 more)

### Community 7 - "alerts.py"
Cohesion: 0.17
Nodes (11): compose(), holding_exits(), new_topic(), portfolio_threat(), run(), send(), signal_lines(), todays_signals() (+3 more)

### Community 8 - "breakout_rider.py"
Cohesion: 0.19
Nodes (9): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+1 more)

### Community 9 - "sharkfin/__init__.py"
Cohesion: 0.15
Nodes (6): stat(), tile(), pct(), stage_pill(), updown(), fmt_pct()

### Community 10 - "day_night.py"
Cohesion: 0.12
Nodes (17): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+9 more)

### Community 11 - "live.py"
Cohesion: 0.09
Nodes (21): br_backtest(), last_years(), sp500_table(), universe(), yahoo_period(), breakout_today(), dive_zone_latest(), dive_zone_misses() (+13 more)

### Community 12 - "catalysts.py"
Cohesion: 0.10
Nodes (20): catalysts_view(), _col(), core_long_checklist(), core_long_screen(), earnings_beat_flag(), earnings_summary(), filing_change(), insider_summary() (+12 more)

### Community 13 - "sentiment.py"
Cohesion: 0.14
Nodes (13): aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise(), label(), rank_articles() (+5 more)

### Community 14 - "data.py"
Cohesion: 0.09
Nodes (22): alpaca_daily(), analyst_data(), load(), financials(), history(), industry_members(), info(), infos() (+14 more)

### Community 15 - "test_app.py"
Cohesion: 0.15
Nodes (19): offline(), _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_page_renders() (+11 more)

### Community 16 - "ui.py"
Cohesion: 0.08
Nodes (23): switch_strip(), asset(), checklist(), compact_frame(), disclaimer(), fetch_all(), _finite(), fmt_big() (+15 more)

### Community 18 - "nq_regimes.py"
Cohesion: 0.11
Nodes (18): _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix(), day_router(), fear_bounce() (+10 more)

### Community 19 - "neat_core.py"
Cohesion: 0.18
Nodes (6): genome_from_json(), Conn, Genome, Innovations, Neat, Node

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.15
Nodes (13): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+5 more)

### Community 21 - "math"
Cohesion: 0.08
Nodes (21): download(), surface(), merton_skew(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions() (+13 more)

### Community 22 - "factors.py"
Cohesion: 0.15
Nodes (15): backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical() (+7 more)

### Community 23 - "catalyst_lab.py"
Cohesion: 0.08
Nodes (25): beat_model(), breadth(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table() (+17 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 25 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.15
Nodes (12): bs(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied(), _opex_fly() (+4 more)

### Community 27 - "walkforward.py"
Cohesion: 0.10
Nodes (14): gate_grid(), cut(), _day(), Fold, folds(), grid(), _neighbours(), pick() (+6 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.15
Nodes (25): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+17 more)

### Community 29 - "Day"
Cohesion: 0.14
Nodes (19): _call_wall_fade(), _neg_gamma_breakout(), walls(), bollinger_fade(), bracket(), Day, day_long_only(), ema_cross_5m() (+11 more)

### Community 30 - "test_nq_lab.py"
Cohesion: 0.20
Nodes (11): _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result(), test_day_trades_decide_each_bar_from_earlier_bars_only(), test_gex_plays_decide_from_earlier_bars_only(), test_router_only_learns_from_finished_days() (+3 more)

### Community 31 - "leader_dip.py"
Cohesion: 0.10
Nodes (20): dive_zone_status(), _align(), _band(), drop_recent_misses(), latest(), missed_recently(), misses_from_histories(), percentile_against() (+12 more)

### Community 32 - "run"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 33 - "indicators.py"
Cohesion: 0.06
Nodes (36): compare(), positions(), run(), Strategy, build_features(), adx(), atr(), bollinger() (+28 more)

### Community 34 - "pandas"
Cohesion: 0.15
Nodes (21): bundled_misses(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_earnings_frame_reports_five_year_average_eps(), test_falling_knife_gets_no_reversal_credit(), test_kalshi_uses_the_next_meeting_and_market_codes() (+13 more)

### Community 35 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 36 - "Sign-in and private portfolios: setup"
Cohesion: 0.18
Nodes (9): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Moving to your own domain later, Sign-in and private portfolios: setup, "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import (+1 more)

### Community 37 - "cached"
Cohesion: 0.13
Nodes (16): _copy(), _is_empty(), prefetch(), deco(), cached(), from_disk(), key_of(), load() (+8 more)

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
Cohesion: 0.09
Nodes (16): _bad(), _broken(), broken_columns(), build(), fill(), fill_close(), _from_alpaca(), load() (+8 more)

### Community 43 - "sharkfin/playbook.py"
Cohesion: 0.16
Nodes (14): best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix(), sleeve() (+6 more)

### Community 44 - "load"
Cohesion: 0.20
Nodes (4): fetch(), intraday_frames(), load(), trailing_pct()

### Community 47 - "test_core.py"
Cohesion: 0.07
Nodes (20): _earn_table(), _one_day_matrix(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_drawdown_simple(), test_earnings_beat_flag(), test_earnings_factors_use_only_past_reports(), test_empty_results_are_not_saved_to_disk() (+12 more)

### Community 48 - "store.py"
Cohesion: 0.16
Nodes (13): auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), hash_id(), _headers(), _read_file(), _secrets() (+5 more)

### Community 49 - "_load"
Cohesion: 0.12
Nodes (11): overview(), color(), day_color(), init_state(), _load(), load_list(), mode(), setup() (+3 more)

### Community 50 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.13
Nodes (11): 1. Look-ahead: none found, 2. The live scan matches the backtest, 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026 (+3 more)

### Community 51 - "test_audit.py"
Cohesion: 0.15
Nodes (8): _bought_by(), _panel(), _scramble_after(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_dive_zone_backtest_is_blind_to_later_prices(), test_earnings_miss_check_is_blind_to_later_reports(), test_every_signal_is_the_same_with_the_future_cut_off(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day()

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 53 - "neuro_lab.py"
Cohesion: 0.23
Nodes (6): safe_fitness(), evolve(), _fit(), sharpe(), StatArbTask, stats_of()

### Community 54 - "draw"
Cohesion: 0.23
Nodes (12): Animation Loop (30 fps throttle), draw(), finState(), horizon(), SharkFin Landing Sea Animation, lineAt(), moonX(), paintSky() (+4 more)

### Community 55 - "download_ohlcv"
Cohesion: 0.22
Nodes (5): download_ohlcv(), _fetch(), get(), _naive(), point_in_time_ohlcv()

### Community 56 - "math"
Cohesion: 0.14
Nodes (10): atr(), deflated_sharpe(), _folds_beating_cash(), main(), night_returns(), overnight_hold(), rotation(), stats() (+2 more)

### Community 57 - "strategy_lab.py"
Cohesion: 0.19
Nodes (10): _add(), build_tab(), condition_rows(), lab_walk_forward(), leader_dip_run(), multi_run(), _remove(), rules_key() (+2 more)

### Community 58 - "edge_lab.py"
Cohesion: 0.10
Nodes (26): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), earnings_frames(), main(), pit_sector() (+18 more)

### Community 59 - "SharkFin App"
Cohesion: 0.19
Nodes (12): AI Analyst Research Note (Claude), Alpaca Market Data (read-only), News Page, Portfolio Page (Risk + Optimizer), Research & Valuation Page, SEC EDGAR Filings, SharkFin App, Stock Catalysts (+4 more)

### Community 60 - "targets.py"
Cohesion: 0.29
Nodes (4): entry_range(), _ok(), price_target(), rsi_pullback_price()

### Community 61 - "alpaca_bars"
Cohesion: 0.10
Nodes (14): alpaca_bars(), chunk(), _alpaca_get(), alpaca_keys(), download_prices(), intraday_bars(), latest_trade(), _parse_spells() (+6 more)

### Community 62 - "today_view"
Cohesion: 0.18
Nodes (9): today_view(), breadth(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret(), sector_leaders() (+1 more)

### Community 63 - "voice.py"
Cohesion: 0.14
Nodes (12): voice_box(), brief_text(), last2(), _clean(), Command, _component(), mic(), _num() (+4 more)

### Community 64 - "backtest"
Cohesion: 0.17
Nodes (10): _market_gap(), backtest(), market_on(), _members(), signal_frames(), carry_forward(), _panel(), test_leader_dip_backtest_fills_limits_and_exits() (+2 more)

### Community 65 - "research.py"
Cohesion: 0.18
Nodes (8): index_panel(), market_beta(), peer_table(), sector_view(), stock_ratings(), zone_study(), to_gics(), blume_adjusted_beta()

### Community 66 - "test_leaks.py"
Cohesion: 0.21
Nodes (9): clean_text(), offline(), _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_factor_replay_keeps_a_holding_that_stops_trading_in_the_average(), test_limit_fill_and_target_on_the_same_bar_do_not_both_count(), test_members_only_trade_while_in_the_index(), test_negative_shifts_are_only_trade_outcomes() (+1 more)

### Community 67 - "run_command"
Cohesion: 0.18
Nodes (9): Code, price_of(), account_box(), guest_notice(), _resolve(), run_command(), _save(), save_list() (+1 more)

### Community 68 - "frontier_build.py"
Cohesion: 0.19
Nodes (8): evolve_all(), _genome(), genome_json(), original_s1(), original_s2(), publish(), tag_of(), load_px()

### Community 69 - "json"
Cohesion: 0.25
Nodes (5): api_key(), available(), _default(), stream_answer(), stream_report()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.16
Nodes (9): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), test_claude_reply_is_cleaned(), test_oversized_image_refused_before_decoding() (+1 more)

### Community 72 - "test_alerts.py"
Cohesion: 0.26
Nodes (8): threat_line(), Threat, test_compose_signals_exits_and_threat(), test_quiet_day_sends_nothing(), test_run_sends_per_user_and_saves_state(), test_send_refuses_bad_topic(), test_threat_only_when_it_rises_or_is_high(), _th()

### Community 73 - "swing_engine.py"
Cohesion: 0.12
Nodes (8): 3. A cash-timing shortcut in the engine (fixed: see section 8), daily_cash(), panel_adx(), panel_atr(), run(), stats(), test_engine_cash_returns_split_at_the_open(), test_cash_before_the_first_yield_is_not_back_filled()

### Community 74 - "neat_core.py"
Cohesion: 0.24
Nodes (5): activate(), Config, topo_order(), visit(), test_neat_learns_a_product_rule_and_stays_acyclic()

### Community 75 - "data.py"
Cohesion: 0.09
Nodes (18): render(), report_change(), _tone_line(), html_to_text(), all_symbols(), _edgar_filings(), market_status(), nasdaq100() (+10 more)

### Community 77 - "test_catalyst_lab.py"
Cohesion: 0.15
Nodes (9): Play, radar(), stage(), stage_history(), stats(), Theme, test_speculation_stage_history_uses_only_past_prices(), test_broken_stage() (+1 more)

### Community 78 - "raw_features"
Cohesion: 0.31
Nodes (3): market_features(), raw_features(), to_cube()

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 80 - "valuation.py"
Cohesion: 0.07
Nodes (21): dcf(), DCFResult, default_growth(), fair_value_summary(), forward_growth(), implied_prices(), justified_pb_value(), market_percentile() (+13 more)

### Community 81 - "scanner.py"
Cohesion: 0.23
Nodes (6): get_universe(), load_scan(), rated(), scan(), scan_data(), sector_ratings()

### Community 82 - "starting_fcf"
Cohesion: 0.32
Nodes (4): net_buyback_yield(), normalized_fcf(), starting_fcf(), _v()

### Community 83 - "load"
Cohesion: 0.22
Nodes (5): prices(), download(), get(), load(), all_tickers()

### Community 84 - "ratings.py"
Cohesion: 0.17
Nodes (9): _blend(), price_components(), ratings(), sector_context(), sector_rank(), shark_score(), value_inputs(), test_sector_context() (+1 more)

### Community 85 - "Identity"
Cohesion: 0.13
Nodes (15): Identity, load(), _local_path(), save(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises(), test_cloud_round_trip() (+7 more)

### Community 86 - "Forecasts Page (Walk-forward Ensemble)"
Cohesion: 0.29
Nodes (4): Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation, anthropic dependency (optional AI analyst), statsmodels / scipy dependencies

### Community 88 - "opex_days"
Cohesion: 0.21
Nodes (6): opex_days(), opex_week(), evaluate(), day_view(), known(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

### Community 90 - "streamlit"
Cohesion: 0.18
Nodes (20): backtest_summary(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_backtest() (+12 more)

### Community 91 - "Strategy check, Dec 19 2026"
Cohesion: 0.40
Nodes (4): Breakout Rider without hindsight, Fresh data, Strategy check, Dec 19 2026, Twelve ideas, rules fixed before seeing results

### Community 92 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 93 - "numpy"
Cohesion: 0.08
Nodes (24): bs_price(), crash_odds(), features_from_fits(), fit_error(), forward_record(), implied_vol(), load(), load_csv() (+16 more)

### Community 94 - "run_one"
Cohesion: 0.33
Nodes (3): first_usable(), run_one(), Strategy

### Community 95 - "_filings"
Cohesion: 0.40
Nodes (3): _filings(), esc(), result_button()

### Community 96 - "_intraday_ttl"
Cohesion: 0.40
Nodes (3): _intraday_ttl(), test_intraday_cache_is_short_while_the_market_is_open(), f()

### Community 97 - "walk_forward"
Cohesion: 0.40
Nodes (3): walk_forward(), evaluate(), weight_presets()

### Community 98 - "fakes.py"
Cohesion: 0.16
Nodes (18): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+10 more)

### Community 99 - "describe"
Cohesion: 0.50
Nodes (3): describe(), expr(), cb()

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `Strategy Returns Research Data`, `Shark Fin Over Waves Icon`, `Offline Page Tests (tests/fakes.py)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 753 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Code` connect `run_command` to `_load`, `Sign-in and private portfolios: setup`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Financials` (e.g. with `financials()` and `quarterly_financials()`) actually correct?**
  _`Financials` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Core Longs Screen`, `Could Run Screen`, `Strategy Returns Research Data` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pickle` be split into smaller, more focused modules?**
  _Cohesion score 0.09848484848484848 - nodes in this community are weakly interconnected._
- **Why does `Sign-in and private portfolios: setup` connect `Sign-in and private portfolios: setup` to `run_command`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Should `sec_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08156028368794327 - nodes in this community are weakly interconnected._
- **Why does `SharkFin README` connect `Sign-in and private portfolios: setup` to `Forecasts Page (Walk-forward Ensemble)`, `SharkFin App`, `Phone alerts (free, through ntfy)`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._