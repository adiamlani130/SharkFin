# Graph Report - sharkfin  (2026-12-22)

## Corpus Check
- 92 files · ~220,638 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 69 file(s) not represented in the graph (top: .csv 66, (none) 1, .toml 1)

## Summary
- 2171 nodes · 5589 edges · 105 communities (94 shown, 11 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 166 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6d1ceea9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Financials
- pickle
- sec_lab.py
- risk.py
- Top Performers Page
- forecasting.py
- scan_data
- neuro_lab.py
- breakout_rider.py
- home.py
- day_night.py
- live.py
- DataFrame
- sentiment.py
- data.py
- test_app.py
- test_audit.py
- sharkfin/__init__.py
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
- run
- ui.py
- SharkFin audit, Dec 4 2026
- swing.py
- Results
- neuro_lab.py
- draw
- DataFrame
- catalysts.py
- strategy_lab.py
- edge_lab.py
- SharkFin App
- targets.py
- alpaca_bars
- today_view
- voice.py
- DataFrame
- research.py
- numpy
- test_leaks.py
- frontier_build.py
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- levels.py
- swing_engine.py
- test_catalyst_lab.py
- ttl_cache
- swing_tab
- test_catalyst_lab.py
- backtest.py
- 2. How the Speculation Radar finds themes, and whether that works
- backtest_price_composite
- scanner.py
- walk_forward
- download
- ratings.py
- store.py
- Forecasts Page (Walk-forward Ensemble)
- GarchFit
- opex_days
- GradientBoostingML
- streamlit
- Strategy check, Dec 19 2026
- ping
- numpy
- _intraday_ttl
- test_rss_feeds_download_with_a_timeout
- builder.py
- C
- fakes.py
- describe
- risk_contributions
- hurst_exponent
- technical_signal
- follow_up
- test_failed_downloads_are_remembered_briefly_and_keep_the_last_good_answer

## God Nodes (most connected - your core abstractions)
1. `ttl_cache()` - 50 edges
2. `Financials` - 39 edges
3. `_line()` - 28 edges
4. `build_tab()` - 27 edges
5. `catalysts_view()` - 25 edges
6. `main()` - 25 edges
7. `backtest()` - 23 edges
8. `_sw()` - 22 edges
9. `quality_metrics()` - 22 edges
10. `sp500_members()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `2. The live scan matches the backtest` --references--> `test_dive_zone_live_reading_matches_the_backtest_signal()`  [INFERRED]
  docs/AUDIT_2026_12.md → tests/test_audit.py
- `2. The live scan matches the backtest` --references--> `test_breakout_live_reading_matches_the_backtest_signal()`  [INFERRED]
  docs/AUDIT_2026_12.md → tests/test_audit.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (105 total, 11 thin omitted)

### Community 0 - "Financials"
Cohesion: 0.06
Nodes (29): core_long_checklist(), net_buyback_yield(), altman_z(), dcf(), DCFResult, default_growth(), Financials, implied_prices() (+21 more)

### Community 1 - "pickle"
Cohesion: 0.12
Nodes (17): _cached_panel(), _call_file(), _call_load(), _call_save(), code_version(), _earnings_fresh(), _earnings_from_disk(), earnings_history() (+9 more)

### Community 2 - "sec_lab.py"
Cohesion: 0.08
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 3 - "risk.py"
Cohesion: 0.17
Nodes (15): annualized_return(), annualized_vol(), beta_alpha(), blume_adjusted_beta(), calmar_ratio(), cornish_fisher_var(), drawdown_series(), historical_cvar() (+7 more)

### Community 4 - "Top Performers Page"
Cohesion: 0.19
Nodes (11): Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Market Dashboard Page, Market Regime Light, SharkFin Ratings and Shark Score, Strategy Lab Page, Strategy Playbook Page (+3 more)

### Community 5 - "forecasting.py"
Cohesion: 0.09
Nodes (16): run_forecast(), ArimaModel, BayesianDrift, DampedTrendETS, ensemble_forecast(), fit_garch(), nll(), ForecastResult (+8 more)

### Community 6 - "scan_data"
Cohesion: 0.10
Nodes (14): load_scan(), scan_data(), earnings_histories(), info(), infos(), market_caps(), peers_for(), prefetch() (+6 more)

### Community 7 - "neuro_lab.py"
Cohesion: 0.20
Nodes (4): market_features(), OverlayTask, raw_features(), to_cube()

### Community 8 - "breakout_rider.py"
Cohesion: 0.19
Nodes (9): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+1 more)

### Community 9 - "home.py"
Cohesion: 0.08
Nodes (22): stat(), tile(), catalysts_view(), _filings(), switch_strip(), card(), pct(), stage_pill() (+14 more)

### Community 10 - "day_night.py"
Cohesion: 0.11
Nodes (18): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+10 more)

### Community 11 - "live.py"
Cohesion: 0.08
Nodes (22): br_backtest(), todays_signals(), last_years(), sp500_table(), universe(), yahoo_period(), breakout_today(), dive_zone_latest() (+14 more)

### Community 12 - "DataFrame"
Cohesion: 0.12
Nodes (14): could_run_tab(), _col(), core_long_screen(), could_run(), earnings_beat_flag(), earnings_summary(), insider_summary(), revision_balance() (+6 more)

### Community 13 - "sentiment.py"
Cohesion: 0.11
Nodes (18): render(), _tone_line(), aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise() (+10 more)

### Community 14 - "data.py"
Cohesion: 0.11
Nodes (18): all_symbols(), analyst_data(), load(), _edgar_filings(), financials(), industry_members(), market_status(), news() (+10 more)

### Community 15 - "test_app.py"
Cohesion: 0.14
Nodes (22): offline(), _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_page_renders() (+14 more)

### Community 16 - "test_audit.py"
Cohesion: 0.14
Nodes (10): _bought_by(), _panel(), _scramble_after(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_broken_price_feeds_are_dropped_but_real_crashes_are_kept(), test_dive_zone_backtest_is_blind_to_later_prices(), test_dive_zone_live_reading_matches_the_backtest_signal(), test_earnings_miss_check_is_blind_to_later_reports() (+2 more)

### Community 17 - "sharkfin/__init__.py"
Cohesion: 0.12
Nodes (5): reload_changed_sharkfin(), make_ohlcv(), ohlcv(), price_panel(), _saved_results_per_test()

### Community 18 - "nq_regimes.py"
Cohesion: 0.11
Nodes (19): evaluate(), swing_returns(), _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix() (+11 more)

### Community 19 - "neat_core.py"
Cohesion: 0.12
Nodes (12): genome_from_json(), activate(), Config, Conn, Genome, Innovations, Neat, Node (+4 more)

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.18
Nodes (11): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+3 more)

### Community 21 - "math"
Cohesion: 0.10
Nodes (19): download(), surface(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions(), fit_merton() (+11 more)

### Community 22 - "factors.py"
Cohesion: 0.14
Nodes (15): composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical(), price_factor_frame() (+7 more)

### Community 23 - "catalyst_lab.py"
Cohesion: 0.10
Nodes (22): beat_model(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table(), first_in() (+14 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 25 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.13
Nodes (16): bs(), _call_wall_fade(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied() (+8 more)

### Community 27 - "walkforward.py"
Cohesion: 0.10
Nodes (14): gate_grid(), cut(), _day(), Fold, folds(), grid(), _neighbours(), pick() (+6 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.15
Nodes (25): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+17 more)

### Community 29 - "Day"
Cohesion: 0.12
Nodes (18): bollinger_fade(), bracket(), Day, evaluate(), day_long_only(), day_view(), ema_cross_5m(), _ema_rows() (+10 more)

### Community 30 - "test_nq_lab.py"
Cohesion: 0.20
Nodes (11): _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result(), test_day_trades_decide_each_bar_from_earlier_bars_only(), test_gex_plays_decide_from_earlier_bars_only(), test_router_only_learns_from_finished_days() (+3 more)

### Community 31 - "leader_dip.py"
Cohesion: 0.11
Nodes (19): dive_zone_status(), _align(), backtest(), _band(), latest(), market_on(), _members(), percentile_against() (+11 more)

### Community 32 - "run"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 33 - "indicators.py"
Cohesion: 0.15
Nodes (19): build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema(), macd() (+11 more)

### Community 34 - "pandas"
Cohesion: 0.25
Nodes (13): bundled_misses(), closes(), _earnings(), test_backtest_misses_only_remove_buys(), test_breakout_buy_ok_only_removes_trades(), test_drop_recent_misses_switches_off_only_those_signals(), test_earnings_frames_count_from_the_reaction_day(), test_missed_recently_uses_the_last_report_only() (+5 more)

### Community 35 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 36 - "Sign-in and private portfolios: setup"
Cohesion: 0.18
Nodes (9): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Moving to your own domain later, Sign-in and private portfolios: setup, "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import (+1 more)

### Community 37 - "cached"
Cohesion: 0.38
Nodes (9): _copy(), _is_empty(), deco(), cached(), from_disk(), key_of(), load(), wrapper() (+1 more)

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
Cohesion: 0.17
Nodes (13): best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix(), sleeve() (+5 more)

### Community 44 - "load"
Cohesion: 0.07
Nodes (16): atr(), deflated_sharpe(), fetch(), first_usable(), _folds_beating_cash(), intraday_frames(), known(), load() (+8 more)

### Community 47 - "test_core.py"
Cohesion: 0.08
Nodes (23): fair_value_summary(), forward_growth(), _earn_table(), _panel(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_drawdown_simple(), test_earnings_factors_use_only_past_reports() (+15 more)

### Community 48 - "run"
Cohesion: 0.23
Nodes (9): compare_templates(), condition_mask(), run(), series(), signals(), summarize(), template(), warmup() (+1 more)

### Community 49 - "ui.py"
Cohesion: 0.07
Nodes (27): Code, price_of(), account_box(), asset(), color(), day_color(), disclaimer(), fetch_all() (+19 more)

### Community 50 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.20
Nodes (8): 1. Look-ahead: none found, 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026, test_theme_basket_keeps_a_foreign_listing_return_across_holidays()

### Community 51 - "swing.py"
Cohesion: 0.22
Nodes (7): clean(), _frame(), rule_checks(), rules(), scan(), stock_status(), test_swing_choice_rules_and_status()

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 53 - "neuro_lab.py"
Cohesion: 0.18
Nodes (7): evolve(), _fit(), load_px(), sharpe(), StatArbTask, stats_of(), TimingTask

### Community 54 - "draw"
Cohesion: 0.23
Nodes (12): Animation Loop (30 fps throttle), draw(), finState(), horizon(), SharkFin Landing Sea Animation, lineAt(), moonX(), paintSky() (+4 more)

### Community 55 - "DataFrame"
Cohesion: 0.12
Nodes (12): factor_backtest(), download_ohlcv(), download_prices(), _fetch(), get(), _naive(), _parse_spells(), point_in_time_ohlcv() (+4 more)

### Community 56 - "catalysts.py"
Cohesion: 0.26
Nodes (8): filing_change(), html_to_text(), new_sentences(), risk_factors_section(), _sentences(), text_similarity(), clean_text(), test_filing_change_finds_new_risk_language()

### Community 57 - "strategy_lab.py"
Cohesion: 0.11
Nodes (17): build_tab(), _cat(), catalyst_tab(), condition_rows(), lab_walk_forward(), leader_dip_run(), leader_dip_tab(), _load() (+9 more)

### Community 58 - "edge_lab.py"
Cohesion: 0.11
Nodes (25): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), earnings_frames(), main(), pit_sector() (+17 more)

### Community 59 - "SharkFin App"
Cohesion: 0.19
Nodes (12): AI Analyst Research Note (Claude), Alpaca Market Data (read-only), News Page, Portfolio Page (Risk + Optimizer), Research & Valuation Page, SEC EDGAR Filings, SharkFin App, Stock Catalysts (+4 more)

### Community 60 - "targets.py"
Cohesion: 0.29
Nodes (4): entry_range(), _ok(), price_target(), rsi_pullback_price()

### Community 61 - "alpaca_bars"
Cohesion: 0.18
Nodes (8): alpaca_bars(), chunk(), _alpaca_get(), alpaca_keys(), intraday_bars(), latest_trade(), _session(), day_night_today()

### Community 62 - "today_view"
Cohesion: 0.18
Nodes (9): today_view(), breadth(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret(), sector_leaders() (+1 more)

### Community 63 - "voice.py"
Cohesion: 0.14
Nodes (12): voice_box(), brief_text(), last2(), _clean(), Command, _component(), mic(), _num() (+4 more)

### Community 64 - "DataFrame"
Cohesion: 0.17
Nodes (8): 2. The live scan matches the backtest, drop_recent_misses(), missed_recently(), misses_from_histories(), recent_miss(), report_days(), sector_returns(), test_missed_recently_covers_the_same_sessions_as_the_backtest()

### Community 65 - "research.py"
Cohesion: 0.29
Nodes (5): index_panel(), market_beta(), peer_table(), sector_view(), zone_study()

### Community 66 - "numpy"
Cohesion: 0.16
Nodes (13): bs_price(), crash_odds(), fit_error(), implied_vol(), merton_iv(), merton_price(), return_density(), surface_grid() (+5 more)

### Community 67 - "test_leaks.py"
Cohesion: 0.24
Nodes (7): offline(), _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_limit_fill_and_target_on_the_same_bar_do_not_both_count(), test_members_only_trade_while_in_the_index(), test_negative_shifts_are_only_trade_outcomes(), test_nothing_is_back_filled()

### Community 68 - "frontier_build.py"
Cohesion: 0.23
Nodes (7): evolve_all(), _genome(), genome_json(), original_s1(), original_s2(), publish(), tag_of()

### Community 69 - "json"
Cohesion: 0.25
Nodes (5): api_key(), available(), _default(), stream_answer(), stream_report()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.10
Nodes (11): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), offline(), test_claude_reply_is_cleaned() (+3 more)

### Community 72 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 73 - "swing_engine.py"
Cohesion: 0.11
Nodes (9): 3. A cash-timing shortcut in the engine (fixed: see section 8), daily_cash(), panel_adx(), panel_atr(), run(), stats(), test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day() (+1 more)

### Community 74 - "test_catalyst_lab.py"
Cohesion: 0.23
Nodes (9): breadth(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_falling_knife_gets_no_reversal_credit(), test_first_in_takes_one_entry_per_episode(), test_kalshi_uses_the_next_meeting_and_market_codes() (+1 more)

### Community 75 - "ttl_cache"
Cohesion: 0.10
Nodes (16): report_change(), portfolio_threat(), alpaca_daily(), history(), market_history(), nasdaq100(), risk_free_rate(), sec_document_text() (+8 more)

### Community 76 - "swing_tab"
Cohesion: 0.27
Nodes (7): breakout_tab(), swing_tab(), about(), choices(), my_swing_rules(), swing_choice(), swing_picker()

### Community 77 - "test_catalyst_lab.py"
Cohesion: 0.12
Nodes (10): theme_turn(), Play, radar(), stage(), stage_history(), stats(), Theme, test_speculation_stage_history_uses_only_past_prices() (+2 more)

### Community 78 - "backtest.py"
Cohesion: 0.31
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 80 - "backtest_price_composite"
Cohesion: 0.20
Nodes (7): backtest_price_composite(), walk_forward(), evaluate(), weight_presets(), test_factor_backtest_positive_ic(), test_factor_replay_with_earnings(), test_factor_replay_keeps_a_holding_that_stops_trading_in_the_average()

### Community 81 - "scanner.py"
Cohesion: 0.18
Nodes (12): get_universe(), leader_dip_tab(), log_prices(), log_signals(), market_close(), ratings_tab(), rule_signals(), scan() (+4 more)

### Community 82 - "walk_forward"
Cohesion: 0.32
Nodes (5): knobs(), _set(), tuned(), walk_forward(), evaluate()

### Community 83 - "download"
Cohesion: 0.18
Nodes (6): prices(), download(), get(), load(), turnaround_events(), all_tickers()

### Community 84 - "ratings.py"
Cohesion: 0.14
Nodes (11): stock_ratings(), _blend(), price_components(), ratings(), score_list(), sector_context(), sector_rank(), shark_score() (+3 more)

### Community 85 - "store.py"
Cohesion: 0.05
Nodes (46): compose(), holding_exits(), new_topic(), run(), send(), signal_lines(), threat_line(), valid_topic() (+38 more)

### Community 86 - "Forecasts Page (Walk-forward Ensemble)"
Cohesion: 0.29
Nodes (4): Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation, anthropic dependency (optional AI analyst), statsmodels / scipy dependencies

### Community 88 - "opex_days"
Cohesion: 0.43
Nodes (3): opex_days(), opex_week(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

### Community 90 - "streamlit"
Cohesion: 0.19
Nodes (21): backtest_summary(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_backtest() (+13 more)

### Community 91 - "Strategy check, Dec 19 2026"
Cohesion: 0.40
Nodes (4): Breakout Rider without hindsight, Fresh data, Strategy check, Dec 19 2026, Twelve ideas, rules fixed before seeing results

### Community 92 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 93 - "numpy"
Cohesion: 0.12
Nodes (13): features_from_fits(), forward_record(), load(), load_csv(), market_inputs(), merton_skew(), network_layout(), _read_json() (+5 more)

### Community 96 - "builder.py"
Cohesion: 0.21
Nodes (9): _close(), describe(), describe_strategy(), _fmt_value(), Indicator, label(), _market_gap(), _obv_gap() (+1 more)

### Community 97 - "C"
Cohesion: 0.50
Nodes (4): _add(), C(), _ohlc(), test_builder_fills_next_open_and_stops()

### Community 98 - "fakes.py"
Cohesion: 0.16
Nodes (17): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+9 more)

### Community 99 - "describe"
Cohesion: 0.50
Nodes (3): describe(), expr(), cb()

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `Strategy Returns Research Data`, `Shark Fin Over Waves Icon`, `Offline Page Tests (tests/fakes.py)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 760 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Code` connect `ui.py` to `Sign-in and private portfolios: setup`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Financials` (e.g. with `financials()` and `quarterly_financials()`) actually correct?**
  _`Financials` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Core Longs Screen`, `Could Run Screen`, `Strategy Returns Research Data` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Financials` be split into smaller, more focused modules?**
  _Cohesion score 0.0609009009009009 - nodes in this community are weakly interconnected._
- **Why does `Sign-in and private portfolios: setup` connect `Sign-in and private portfolios: setup` to `ui.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Should `pickle` be split into smaller, more focused modules?**
  _Cohesion score 0.11822660098522167 - nodes in this community are weakly interconnected._
- **Why does `SharkFin README` connect `Sign-in and private portfolios: setup` to `Forecasts Page (Walk-forward Ensemble)`, `SharkFin App`, `Phone alerts (free, through ntfy)`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._