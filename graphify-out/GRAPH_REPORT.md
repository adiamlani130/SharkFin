# Graph Report - SharkFin  (2026-12-28)

## Corpus Check
- 134 files · ~232,179 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 87 file(s) not represented in the graph (top: .csv 83, (none) 1, .toml 1)
- WARNING: 87 of 236 files seen (37%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2786 nodes · 7166 edges · 135 communities (118 shown, 17 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 221 edges (avg confidence: 0.86)
- Token cost: 156,881 input · 0 output

## Graph Freshness
- Built from commit: `8a75e315`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- risk.py
- forecasting.py
- implied.py
- test_decisions.py
- overnight_lab.py
- catalyst_lab.py
- edge_lab.py
- data.py
- allhours_lab.py
- sec_lab.py
- vault.py
- numpy
- Financials
- merton_bs_check.py
- ui.py
- nq_lab.py
- live.py
- ttl_cache
- test_alerts.py
- bs_price
- test_core.py
- sharpe_lab.py
- store.py
- nq_regimes.py
- day_night.py
- factors.py
- indicators.py
- growth_lab.py
- leader_dip.py
- ratings.py
- infos
- steps
- jump_lab.py
- tests.yml
- options_lab.py
- gex.py
- catalysts.py
- sharkfin/speculation.py
- test_leaks.py
- bracket
- re
- load
- DataFrame
- scanner.py
- catalysts_view
- 3. Results
- nq_gex_plays.py
- fakes.py
- events.py
- test_app.py
- sharkfin/__init__.py
- Sign-in and private portfolios: setup
- walkforward.py
- swing_options_lab.py
- sentiment.py
- Round-the-Clock Markets and Early News: What's Real (Round 2)
- pandas
- implied_ui.py
- test_store.py
- assess
- Neat
- today_view
- math
- pytest
- pathlib
- allhours_data.py
- ping
- DataFrame
- bs_price
- breakout_rider.py
- neat_core.py
- test_audit.py
- NQ strategy lab: results (October 2026)
- overnight_data.py
- ai.py
- streamlit
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- br_backtest
- Do Merton and Black-Scholes help with anything real?
- drivers.py
- 2. How the Speculation Radar finds themes, and whether that works
- Series
- screenshot_import.py
- run
- neuro_lab.py
- levels.py
- The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)
- frontier_build.py
- builder.py
- backtest_price_composite
- Options for swing trades: strong plays, hedges and news (Nov 2026)
- pathlib
- load
- SharkFin audit, Dec 4 2026
- Results
- alerts.py
- targets.py
- cached
- dataclasses
- Product decisions (Dec 23 2026)
- alpaca_bars
- raw_features
- day_view
- html
- download_prices
- Options odds and the fear map
- options_triggers.py
- requests
- OverlayTask
- TimingTask
- Strategy check, Dec 19 2026
- .mcp.json
- test_catalyst_lab.py
- CLAUDE.md
- test_leaks.py
- Genome
- walk_forward
- 2. New round-the-clock strategy tests
- run_forecast
- run_one
- kalshi_daily
- readings
- walk_forward
- theme_turn
- Innovations
- _intraday_ttl
- test_rss_feeds_download_with_a_timeout
- first_in
- carry_forward
- run
- blume_adjusted_beta

## God Nodes (most connected - your core abstractions)
1. `ttl_cache()` - 48 edges
2. `Financials` - 36 edges
3. `build_tab()` - 28 edges
4. `_line()` - 28 edges
5. `catalysts_view()` - 26 edges
6. `download_prices()` - 25 edges
7. `main()` - 25 edges
8. `history()` - 24 edges
9. `backtest()` - 23 edges
10. `quality_metrics()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `7. What to re-run later` --references--> `spread_job()`  [INFERRED]
  docs/OVERNIGHT_LAB.md → research/overnight_data.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `6. What to re-run later` --references--> `first_nights_job()`  [INFERRED]
  docs/ALL_HOURS_LAB.md → research/allhours_data.py

## Import Cycles
- 2-file cycle: `sharkfin/data.py -> sharkfin/vault.py -> sharkfin/data.py`

## Communities (135 total, 17 thin omitted)

### Community 0 - "risk.py"
Cohesion: 0.21
Nodes (14): summarize(), annualized_return(), annualized_vol(), beta_alpha(), calmar_ratio(), cornish_fisher_var(), drawdown_series(), historical_cvar() (+6 more)

### Community 1 - "forecasting.py"
Cohesion: 0.06
Nodes (24): ArimaModel, BayesianDrift, DampedTrendETS, earnings_drift(), ensemble_forecast(), event_jumps(), event_steps(), fit_garch() (+16 more)

### Community 2 - "implied.py"
Cohesion: 0.05
Nodes (38): fit_symbol(), _get(), _hdr(), main(), monthly_expiries(), occ(), option_bars(), rate() (+30 more)

### Community 3 - "test_decisions.py"
Cohesion: 0.12
Nodes (16): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), exposure_warnings(), hrp(), max_sharpe(), min_variance() (+8 more)

### Community 4 - "overnight_lab.py"
Cohesion: 0.09
Nodes (29): boats_night(), classify(), decomposition(), earnings_paths(), earnings_table(), _hour_vwap(), lead_lag(), _load() (+21 more)

### Community 5 - "catalyst_lab.py"
Cohesion: 0.15
Nodes (11): beat_model(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table(), load(), main() (+3 more)

### Community 6 - "edge_lab.py"
Cohesion: 0.11
Nodes (25): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), earnings_frames(), main(), publish_dive_zone() (+17 more)

### Community 7 - "data.py"
Cohesion: 0.09
Nodes (20): _get(), alpaca_bars(), chunk(), alpaca_daily(), _alpaca_get(), alpaca_keys(), _cached_panel(), _call_file() (+12 more)

### Community 8 - "allhours_lab.py"
Cohesion: 0.11
Nodes (27): ann_stats(), btc_at(), btc_open_gap(), chip_overnight(), crypto_closes(), crypto_day_night_by_year(), crypto_hour_rule(), crypto_hour_stability() (+19 more)

### Community 9 - "sec_lab.py"
Cohesion: 0.08
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 10 - "vault.py"
Cohesion: 0.14
Nodes (11): _bad(), _broken(), broken_columns(), build(), fill(), fill_close(), _from_alpaca(), load() (+3 more)

### Community 11 - "numpy"
Cohesion: 0.09
Nodes (27): bs_price(), crash_odds(), features_from_fits(), fit_error(), forward_record(), genome_from_json(), implied_vol(), load() (+19 more)

### Community 12 - "Financials"
Cohesion: 0.13
Nodes (10): net_buyback_yield(), altman_z(), Financials, _line(), piotroski_f_score(), quality_metrics(), ScoreResult, _v() (+2 more)

### Community 13 - "merton_bs_check.py"
Cohesion: 0.10
Nodes (25): approx_dividend(), breakout_real(), daily_option_bars(), gate_study(), gated(), jump_share(), main(), maxdd() (+17 more)

### Community 14 - "ui.py"
Cohesion: 0.07
Nodes (25): Code, price_of(), hash_id(), identity(), account_box(), alerts_box(), asset(), color() (+17 more)

### Community 15 - "nq_lab.py"
Cohesion: 0.15
Nodes (25): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+17 more)

### Community 16 - "live.py"
Cohesion: 0.11
Nodes (15): all_symbols(), last_years(), search(), sp500_table(), universe(), yahoo_period(), dive_zone_misses(), dive_zone_walk_forward() (+7 more)

### Community 17 - "ttl_cache"
Cohesion: 0.10
Nodes (19): analyst_data(), load(), _edgar_filings(), financials(), important_filings(), industry_members(), nasdaq100(), quarterly_financials() (+11 more)

### Community 18 - "test_alerts.py"
Cohesion: 0.14
Nodes (13): compose(), strategy_lines(), threat_line(), upcoming_reports(), Threat, _no_earnings_lookup(), test_compose_adds_own_strategy_earnings_and_shark(), test_compose_threat() (+5 more)

### Community 19 - "bs_price"
Cohesion: 0.17
Nodes (9): bs_delta(), calibrate(), check_fit(), fit_real_smiles(), main(), model_iv(), run(), stats() (+1 more)

### Community 20 - "test_core.py"
Cohesion: 0.07
Nodes (20): forward_growth(), _earn_table(), _one_day_matrix(), test_drawdown_simple(), test_earnings_factors_use_only_past_reports(), test_empty_results_are_not_saved_to_disk(), test_ensemble_forecast_is_deterministic_and_coherent(), test_failed_downloads_are_remembered_briefly_and_keep_the_last_good_answer() (+12 more)

### Community 21 - "sharpe_lab.py"
Cohesion: 0.12
Nodes (21): both(), cost_of(), fear_day_long(), _hold(), ibs_basket(), inverse_vol_blend(), load(), main() (+13 more)

### Community 22 - "store.py"
Cohesion: 0.13
Nodes (17): _cloud_load(), _cloud_sign(), record(), app_load(), app_save(), auth_configured(), cloud_all(), _cloud_read() (+9 more)

### Community 23 - "nq_regimes.py"
Cohesion: 0.11
Nodes (19): evaluate(), day_view(), _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix() (+11 more)

### Community 24 - "day_night.py"
Cohesion: 0.12
Nodes (17): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+9 more)

### Community 25 - "factors.py"
Cohesion: 0.16
Nodes (14): composite_scores(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical(), price_factor_frame(), sector_neutral_z() (+6 more)

### Community 26 - "indicators.py"
Cohesion: 0.11
Nodes (24): positions(), build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema() (+16 more)

### Community 27 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 28 - "leader_dip.py"
Cohesion: 0.09
Nodes (21): backtest(), drop_recent_misses(), follow_up(), _members(), missed_recently(), misses_from_histories(), plus_frames(), recent_miss() (+13 more)

### Community 29 - "ratings.py"
Cohesion: 0.16
Nodes (10): _blend(), price_components(), ratings(), sec_quality(), sector_context(), sector_rank(), shark_score(), to_gics() (+2 more)

### Community 30 - "infos"
Cohesion: 0.12
Nodes (14): index_panel(), market_beta(), peer_table(), shock_profile(), _shock_profile(), stock_ratings(), zone_study(), info() (+6 more)

### Community 31 - "steps"
Cohesion: 0.07
Nodes (29): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+21 more)

### Community 32 - "jump_lab.py"
Cohesion: 0.09
Nodes (19): download(), surface(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions(), implied_vol() (+11 more)

### Community 33 - "tests.yml"
Cohesion: 0.07
Nodes (29): concurrency, cancel-in-progress, group, if, runs-on, steps, timeout-minutes, jobs (+21 more)

### Community 34 - "options_lab.py"
Cohesion: 0.17
Nodes (16): smile_iv(), build_days(), context(), day_snapshot(), grade(), iron_condor(), iron_fly(), leg_price() (+8 more)

### Community 35 - "gex.py"
Cohesion: 0.11
Nodes (13): by_band(), forecast_r2(), main(), band(), band_table(), outlook(), stats(), table() (+5 more)

### Community 36 - "catalysts.py"
Cohesion: 0.10
Nodes (20): clean_text(), _col(), core_long_checklist(), core_long_screen(), earnings_beat_flag(), earnings_summary(), filing_change(), html_to_text() (+12 more)

### Community 37 - "sharkfin/speculation.py"
Cohesion: 0.12
Nodes (13): prices(), all_tickers(), Play, radar(), stage(), stage_history(), stats(), Theme (+5 more)

### Community 38 - "test_leaks.py"
Cohesion: 0.12
Nodes (8): daily_cash(), panel_adx(), panel_atr(), run(), stats(), test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day(), test_cash_before_the_first_yield_is_not_back_filled()

### Community 39 - "bracket"
Cohesion: 0.15
Nodes (17): bollinger_fade(), bracket(), Day, _day(), day_long_only(), ema_cross_5m(), _ema_rows(), _filter() (+9 more)

### Community 40 - "re"
Cohesion: 0.15
Nodes (12): voice_box(), brief_text(), last2(), _clean(), Command, _component(), mic(), _num() (+4 more)

### Community 41 - "load"
Cohesion: 0.08
Nodes (15): atr(), deflated_sharpe(), fetch(), _folds_beating_cash(), intraday_frames(), known(), load(), main() (+7 more)

### Community 42 - "DataFrame"
Cohesion: 0.14
Nodes (12): _earnings_fresh(), _earnings_from_disk(), earnings_history(), _earnings_to_disk(), intraday_bars(), _parse_spells(), point_in_time_prices(), _session() (+4 more)

### Community 43 - "scanner.py"
Cohesion: 0.11
Nodes (12): get_universe(), load_scan(), rated(), scan(), scan_data(), sector_ratings(), earnings_histories(), prefetch() (+4 more)

### Community 44 - "catalysts_view"
Cohesion: 0.10
Nodes (19): catalysts_view(), _filings(), render(), report_change(), _tone_line(), compact_frame(), esc(), _finite() (+11 more)

### Community 45 - "3. Results"
Cohesion: 0.07
Nodes (26): 1. What actually changes on Sunday Dec 6, 23-Hour Trading: Where the Edges Are (and Where They Aren't), 2. Data and the honesty rules, 3.10 S&P 500 "overnight winners" keep winning overnight, 3.11 Leveraged ETFs at night, 3.1 Nights carry the market (daily, 1993-2026), 3.2 Where inside the night the money is made (hourly, 2016-2026), 3.3 Can you harvest it? (+18 more)

### Community 46 - "nq_gex_plays.py"
Cohesion: 0.13
Nodes (18): bs(), _call_wall_fade(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied() (+10 more)

### Community 47 - "fakes.py"
Cohesion: 0.14
Nodes (18): graded(), summary(), analyst_data(), _base_info(), download_ohlcv(), download_prices(), financials(), gex_history() (+10 more)

### Community 48 - "events.py"
Cohesion: 0.14
Nodes (8): fda_jumps(), fda_move(), news_day_size(), pdufa_dates(), recent(), size_bucket(), tag(), test_events_tagging_and_fda()

### Community 49 - "test_app.py"
Cohesion: 0.16
Nodes (18): offline(), _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_page_renders() (+10 more)

### Community 50 - "sharkfin/__init__.py"
Cohesion: 0.11
Nodes (4): pct(), stage_pill(), updown(), reload_changed_sharkfin()

### Community 51 - "Sign-in and private portfolios: setup"
Cohesion: 0.08
Nodes (21): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level, 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes) (+13 more)

### Community 52 - "walkforward.py"
Cohesion: 0.11
Nodes (13): gate_grid(), _day(), Fold, folds(), grid(), _neighbours(), pick(), run() (+5 more)

### Community 53 - "swing_options_lab.py"
Cohesion: 0.14
Nodes (13): breakout_calls(), classify(), folder_daily(), hedge_study(), hold_return(), load(), main(), pair_signals() (+5 more)

### Community 54 - "sentiment.py"
Cohesion: 0.16
Nodes (12): aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise(), label(), rank_articles() (+4 more)

### Community 55 - "Round-the-Clock Markets and Early News: What's Real (Round 2)"
Cohesion: 0.12
Nodes (16): 1. Is 23-hour stock trading actually changing anything?, 3.1 Following one person: Trump on Truth Social vs SPY (Jan 20 2025 - May 2026), 3.2 The relays: the Apr 7 2025 "90-day pause" headline, 3.3 SEC filings vs the price (after-close earnings 8-Ks), 3.4 Which sources to watch, ranked by what the evidence supports, 3. Early news sources: who is early, who is right, and can you use it?, 4. Playbook, 5. Honesty notes (+8 more)

### Community 56 - "pandas"
Cohesion: 0.16
Nodes (20): pit_sector(), bundled_misses(), _bars(), test_btc_at_uses_closed_hourly_bars(), test_changing_later_prices_does_not_change_the_signal(), test_entry_is_at_or_after_signal_time(), test_price_at_uses_only_bars_that_ended(), test_segments_cover_every_hour_once() (+12 more)

### Community 57 - "implied_ui.py"
Cohesion: 0.18
Nodes (13): density_chart(), _expiry_label(), fear_animation(), fear_data(), _fear_files(), history_chart(), live_grid(), odds_check_text() (+5 more)

### Community 58 - "test_store.py"
Cohesion: 0.12
Nodes (18): Identity, is_creator(), load(), _local_path(), save(), test_creator_only_for_listed_emails(), FakeResp, test_accounts_are_separate() (+10 more)

### Community 59 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 60 - "Neat"
Cohesion: 0.24
Nodes (4): Conn, Neat, Node, test_neat_learns_a_product_rule_and_stays_acyclic()

### Community 61 - "today_view"
Cohesion: 0.10
Nodes (15): gex_line(), stat(), tile(), today_view(), breadth(), _clean_title(), direction(), headline_drivers() (+7 more)

### Community 62 - "math"
Cohesion: 0.09
Nodes (19): fit_merton(), nll(), merton_logpdf(), merton_cdf(), mood_frame(), mood_study(), normal_cdf(), series() (+11 more)

### Community 63 - "pytest"
Cohesion: 0.16
Nodes (13): cut(), test_fear_map_files_are_consistent(), _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result(), test_day_trades_decide_each_bar_from_earlier_bars_only() (+5 more)

### Community 64 - "pathlib"
Cohesion: 0.17
Nodes (5): add(), hedge_series(), overlay(), ret_over(), stats()

### Community 65 - "allhours_data.py"
Cohesion: 0.18
Nodes (9): crypto_bars(), fetch(), first_nights_job(), _per_symbol(), sp500_now(), entry_spreads(), _get(), quote_samples() (+1 more)

### Community 66 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 67 - "DataFrame"
Cohesion: 0.21
Nodes (9): breadth_setups(), _forward(), _hold_for(), _hold_until(), kalshi_tests(), _perf(), _portfolio(), stage_panel() (+1 more)

### Community 68 - "bs_price"
Cohesion: 0.10
Nodes (14): bs_price(), fit_smile(), implied_vol(), Surface, _at(), drift_call(), event_rows(), grade() (+6 more)

### Community 69 - "breakout_rider.py"
Cohesion: 0.19
Nodes (9): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+1 more)

### Community 70 - "neat_core.py"
Cohesion: 0.20
Nodes (5): activate(), safe_fitness(), topo_order(), visit(), _fit()

### Community 71 - "test_audit.py"
Cohesion: 0.15
Nodes (10): 2. The live scan matches the backtest, _bought_by(), _panel(), _scramble_after(), test_breakout_live_reading_matches_the_backtest_signal(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_broken_price_feeds_are_dropped_but_real_crashes_are_kept(), test_dive_zone_backtest_is_blind_to_later_prices() (+2 more)

### Community 72 - "NQ strategy lab: results (October 2026)"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 73 - "overnight_data.py"
Cohesion: 0.26
Nodes (7): bars_cached(), fetch(), news(), sp500_job(), spread_job(), yahoo_daily(), yahoo_hourly()

### Community 74 - "ai.py"
Cohesion: 0.14
Nodes (10): api_key(), available(), _default(), rules_from_text(), _rules_schema(), stream_answer(), stream_report(), to_strategy() (+2 more)

### Community 75 - "streamlit"
Cohesion: 0.10
Nodes (23): sector_view(), _add(), basket_card(), build_tab(), condition_rows(), lab_walk_forward(), leader_dip_run(), leader_dip_tab() (+15 more)

### Community 76 - "Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)"
Cohesion: 0.12
Nodes (16): 1. The NEAT engine (`research/neat_core.py`), 2. What evolution found, 3. Merton jump-diffusion (`research/jump_lab.py`), A+ and B+: with VIX term structure and jump features as inputs, A. ETF timing from raw bars: no edge, B. Stock stat-arb from raw bars: no better than noise, C. Evolved exposure overlay for Dive Zone and Breakout Rider: failed, Code and files (+8 more)

### Community 77 - "br_backtest"
Cohesion: 0.12
Nodes (11): portfolio_threat(), history(), market_history(), _naive(), risk_free_rate(), tbill_yields(), _treasury(), treasury_yields() (+3 more)

### Community 78 - "Do Merton and Black-Scholes help with anything real?"
Cohesion: 0.12
Nodes (15): 1. The Merton "jump-share gate", graded on data it never saw, 2. Is Merton's "fair volatility" a better risk forecast?, 3. Timing option selling with the volatility premium, 4. Real SPY option prices (Alpaca, Feb 2024 - Dec 2026), 5. Breakout Rider with real 8-month calls, A. Tail-risk meter: does Merton predict bad days better than a bell curve?, B. Stock "shock profile": forecasting next year's -5% days, C. Market mood and confluence (+7 more)

### Community 79 - "drivers.py"
Cohesion: 0.21
Nodes (7): drivers(), earnings_record(), estimate_trend(), _naive(), _num(), _tone(), test_drivers_earnings_record_and_estimates()

### Community 80 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 81 - "Series"
Cohesion: 0.17
Nodes (11): _align(), _band(), latest(), market_on(), percentile_against(), quality_points(), regime(), six_month_gain() (+3 more)

### Community 82 - "screenshot_import.py"
Cohesion: 0.10
Nodes (11): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), offline(), test_claude_reply_is_cleaned() (+3 more)

### Community 83 - "run"
Cohesion: 0.21
Nodes (10): C(), compare_templates(), condition_mask(), run(), series(), signals(), template(), _ohlc() (+2 more)

### Community 84 - "neuro_lab.py"
Cohesion: 0.39
Nodes (3): sharpe(), StatArbTask, stats_of()

### Community 85 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 86 - "The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)"
Cohesion: 0.15
Nodes (12): 1. Stocks and ETFs: nothing reaches 2, 2. Black-Scholes and the implied-vol surface, 3. Twenty years of S&P premium selling (model, checked above), 4. Same-day (0DTE) QQQ and SPY: the one near-2 result, 5. Earnings options (821 real reports, 77 stocks), 6. Our own signals, traded with options (real prices, 2024-2026), Data, Files (+4 more)

### Community 87 - "frontier_build.py"
Cohesion: 0.18
Nodes (9): evolve_all(), _genome(), original_s1(), original_s2(), publish(), tag_of(), Config, evolve() (+1 more)

### Community 88 - "builder.py"
Cohesion: 0.19
Nodes (10): _close(), describe(), describe_strategy(), _fmt_value(), Indicator, label(), luck_test(), _obv_gap() (+2 more)

### Community 89 - "backtest_price_composite"
Cohesion: 0.18
Nodes (7): backtest_price_composite(), earnings_factor_frame(), earnings_history(), test_earnings_frame_reports_five_year_average_eps(), test_factor_backtest_positive_ic(), test_factor_replay_with_earnings(), test_factor_replay_keeps_a_holding_that_stops_trading_in_the_average()

### Community 90 - "Options for swing trades: strong plays, hedges and news (Nov 2026)"
Cohesion: 0.17
Nodes (11): 1. Breakout Rider with calls: the "strong play" version, 2. After a big news day, sell a put instead of buying, 3. Hedges: when they're worth it, Files, Follow-up: how often the two app strategies trade, and what options and hedges do to them, How often they trade (2006-2026 backtests), If you only want a couple of things to watch, Options for swing trades: strong plays, hedges and news (Nov 2026) (+3 more)

### Community 91 - "pathlib"
Cohesion: 0.36
Nodes (4): make_ohlcv(), ohlcv(), price_panel(), _saved_results_per_test()

### Community 92 - "load"
Cohesion: 0.33
Nodes (3): download(), get(), load()

### Community 93 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.18
Nodes (9): 1. Look-ahead: none found, 3. A cash-timing shortcut in the engine (fixed: see section 8), 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026 (+1 more)

### Community 94 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 95 - "alerts.py"
Cohesion: 0.13
Nodes (11): latest_shark_month(), new_topic(), run(), send(), shark_line(), valid_topic(), saved(), history() (+3 more)

### Community 96 - "targets.py"
Cohesion: 0.27
Nodes (5): entry_range(), _ok(), price_target(), rsi_pullback_price(), test_price_target_is_the_analyst_consensus()

### Community 97 - "cached"
Cohesion: 0.38
Nodes (9): _copy(), _is_empty(), deco(), cached(), from_disk(), key_of(), load(), wrapper() (+1 more)

### Community 98 - "dataclasses"
Cohesion: 0.36
Nodes (4): compare(), run(), Strategy, test_backtest_no_lookahead()

### Community 99 - "Product decisions (Dec 23 2026)"
Cohesion: 0.20
Nodes (9): Data and platform, Design and process, Forecasts, Market Dashboard, Product decisions (Dec 23 2026), Research (was Research and Valuation), Strategy Lab, News, Radar, Portfolio, Alerts, Strategy Playbook and backtesting (+1 more)

### Community 100 - "alpaca_bars"
Cohesion: 0.33
Nodes (5): event_windows(), one(), earn_bars(), alpaca_bars(), one()

### Community 101 - "raw_features"
Cohesion: 0.31
Nodes (3): market_features(), raw_features(), to_cube()

### Community 102 - "day_view"
Cohesion: 0.43
Nodes (3): opex_days(), opex_week(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

### Community 103 - "html"
Cohesion: 0.25
Nodes (4): header(), kv(), missing(), tip()

### Community 104 - "download_prices"
Cohesion: 0.12
Nodes (12): _gex(), _mood(), Data and timing, GEX next to the VIX (Dec 27 2026), Results (S&P 500, May 2012 - Dec 23 2026), Where it is used, download_ohlcv(), download_prices() (+4 more)

### Community 105 - "Options odds and the fear map"
Cohesion: 0.29
Nodes (6): Did the odds hold up?, Fear map, How it is computed, Options odds and the fear map, The idea in one breath, What it is not

### Community 106 - "options_triggers.py"
Cohesion: 0.43
Nodes (3): main(), replay(), summary()

### Community 107 - "requests"
Cohesion: 0.24
Nodes (4): earnings_dates(), sec_8k_times(), sec_cik_map(), truth_posts()

### Community 110 - "Strategy check, Dec 19 2026"
Cohesion: 0.40
Nodes (4): Breakout Rider without hindsight, Fresh data, Strategy check, Dec 19 2026, Twelve ideas, rules fixed before seeing results

### Community 111 - ".mcp.json"
Cohesion: 0.50
Nodes (3): alphavantage, context7, firecrawl

### Community 112 - "test_catalyst_lab.py"
Cohesion: 0.33
Nodes (7): breadth(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_falling_knife_gets_no_reversal_credit(), test_stage_panel_matches_the_radar()

### Community 118 - "test_leaks.py"
Cohesion: 0.24
Nodes (7): offline(), _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_limit_fill_and_target_on_the_same_bar_do_not_both_count(), test_members_only_trade_while_in_the_index(), test_negative_shifts_are_only_trade_outcomes(), test_nothing_is_back_filled()

### Community 119 - "Genome"
Cohesion: 0.28
Nodes (5): genome_json(), describe(), expr(), Genome, cb()

### Community 120 - "walk_forward"
Cohesion: 0.32
Nodes (5): knobs(), _set(), tuned(), walk_forward(), evaluate()

### Community 121 - "2. New round-the-clock strategy tests"
Cohesion: 0.29
Nodes (7): 2.1 Crypto, the market that never closes (BTC and ETH hourly, 2021 to Dec 2026), 2.2 Bitcoin ETF and crypto stocks: hold them at night, not in the day, 2.3 Does the crypto-stock open price bitcoin's night correctly?, 2.4 Bitcoin ETF vs bitcoin on Blue Ocean at night (Sep 2024 to Dec 2026), 2.5 Overseas chip results while the US sleeps (ASML ~1 am ET, TSMC ~2 am ET, 2021-2026), 2.6 After-hours earnings, out of sample, 2. New round-the-clock strategy tests

### Community 122 - "run_forecast"
Cohesion: 0.40
Nodes (4): run_forecast(), news(), _parse_date(), _rss()

### Community 123 - "run_one"
Cohesion: 0.33
Nodes (3): first_usable(), run_one(), Strategy

### Community 126 - "walk_forward"
Cohesion: 0.40
Nodes (3): walk_forward(), evaluate(), weight_presets()

## Knowledge Gaps
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Code` connect `ui.py` to `Sign-in and private portfolios: setup`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `forecasting.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05734767025089606 - nodes in this community are weakly interconnected._
- **Why does `Sign-in and private portfolios: setup` connect `Sign-in and private portfolios: setup` to `ui.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `implied.py` be split into smaller, more focused modules?**
  _Cohesion score 0.050286058416139714 - nodes in this community are weakly interconnected._
- **Why does `publish()` connect `frontier_build.py` to `numpy`, `pandas`, `Neat`, `math`, `pathlib`, `ai.py`, `neuro_lab.py`, `TimingTask`, `Genome`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Should `test_decisions.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12310606060606061 - nodes in this community are weakly interconnected._
- **Should `overnight_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08563134978229318 - nodes in this community are weakly interconnected._