# Graph Report - SharkFin  (2026-12-28)

## Corpus Check
- 136 files · ~238,530 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 87 file(s) not represented in the graph (top: .csv 83, (none) 1, .toml 1)
- WARNING: 87 of 238 files seen (37%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2865 nodes · 7474 edges · 118 communities (109 shown, 9 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 228 edges (avg confidence: 0.86)
- Token cost: 156,881 input · 0 output

## Graph Freshness
- Built from commit: `82bae024`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- builder.py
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
- alerts.py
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
- streamlit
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
- download_prices
- catalysts_view
- 3. Results
- nq_gex_plays.py
- fakes.py
- sharkfin/playbook.py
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
- jumps.py
- allhours_data.py
- ping
- fear_map_build.py
- sys
- breakout_rider.py
- neat_core.py
- test_audit.py
- NQ strategy lab: results (October 2026)
- overnight_data.py
- ai.py
- strategy_lab.py
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- br_backtest
- Do Merton and Black-Scholes help with anything real?
- drivers.py
- 2. How the Speculation Radar finds themes, and whether that works
- Series
- screenshot_import.py
- time
- neuro_lab.py
- levels.py
- The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)
- frontier_build.py
- backtest
- test_voice_import.py
- Options for swing trades: strong plays, hedges and news (Nov 2026)
- pathlib
- download
- SharkFin audit, Dec 4 2026
- Results
- tracking.py
- targets.py
- cached
- dataclasses
- Product decisions (Dec 23 2026)
- alpaca_bars
- raw_features
- day_view
- html
- gex_history
- Options odds and the fear map
- options_triggers.py
- forecast_log.py
- OverlayTask
- TimingTask
- Strategy check, Dec 19 2026
- .mcp.json
- hurst_exponent
- CLAUDE.md

## God Nodes (most connected - your core abstractions)
1. `ttl_cache()` - 53 edges
2. `Financials` - 36 edges
3. `build_tab()` - 28 edges
4. `_line()` - 28 edges
5. `catalysts_view()` - 26 edges
6. `main()` - 25 edges
7. `download_prices()` - 25 edges
8. `history()` - 24 edges
9. `backtest()` - 23 edges
10. `bs_price()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `6. What to re-run later` --references--> `first_nights_job()`  [INFERRED]
  docs/ALL_HOURS_LAB.md → research/allhours_data.py
- `7. What to re-run later` --references--> `spread_job()`  [INFERRED]
  docs/OVERNIGHT_LAB.md → research/overnight_data.py
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py

## Import Cycles
- 2-file cycle: `sharkfin/data.py -> sharkfin/vault.py -> sharkfin/data.py`

## Communities (118 total, 9 thin omitted)

### Community 0 - "builder.py"
Cohesion: 0.06
Nodes (43): C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value(), Indicator (+35 more)

### Community 1 - "forecasting.py"
Cohesion: 0.06
Nodes (26): ArimaModel, BayesianDrift, DampedTrendETS, earnings_drift(), ensemble_forecast(), event_jumps(), event_steps(), fit_garch() (+18 more)

### Community 2 - "implied.py"
Cohesion: 0.07
Nodes (29): fit_symbol(), _alpaca_quotes(), black(), build(), clean_quotes(), Distribution, distribution(), fit_expiry() (+21 more)

### Community 3 - "test_decisions.py"
Cohesion: 0.06
Nodes (25): fda_jumps(), fda_move(), news_day_size(), pdufa_dates(), recent(), size_bucket(), tag(), _cluster_var() (+17 more)

### Community 4 - "overnight_lab.py"
Cohesion: 0.09
Nodes (29): boats_night(), classify(), decomposition(), earnings_paths(), earnings_table(), _hour_vwap(), lead_lag(), _load() (+21 more)

### Community 5 - "catalyst_lab.py"
Cohesion: 0.08
Nodes (25): beat_model(), breadth(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table() (+17 more)

### Community 6 - "edge_lab.py"
Cohesion: 0.10
Nodes (27): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), earnings_frames(), load(), main() (+19 more)

### Community 7 - "data.py"
Cohesion: 0.08
Nodes (28): report_change(), html_to_text(), _cached_panel(), _call_file(), _call_load(), _call_save(), _cloud_load(), _cloud_save() (+20 more)

### Community 8 - "allhours_lab.py"
Cohesion: 0.11
Nodes (27): ann_stats(), btc_at(), btc_open_gap(), chip_overnight(), crypto_closes(), crypto_day_night_by_year(), crypto_hour_rule(), crypto_hour_stability() (+19 more)

### Community 9 - "sec_lab.py"
Cohesion: 0.08
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 10 - "vault.py"
Cohesion: 0.07
Nodes (21): _blend(), price_components(), ratings(), sec_quality(), sector_context(), sector_rank(), shark_score(), to_gics() (+13 more)

### Community 11 - "numpy"
Cohesion: 0.09
Nodes (27): bs_price(), crash_odds(), features_from_fits(), fit_error(), forward_record(), genome_from_json(), implied_vol(), load() (+19 more)

### Community 12 - "Financials"
Cohesion: 0.13
Nodes (10): net_buyback_yield(), altman_z(), Financials, _line(), piotroski_f_score(), quality_metrics(), ScoreResult, _v() (+2 more)

### Community 13 - "merton_bs_check.py"
Cohesion: 0.11
Nodes (24): approx_dividend(), breakout_real(), daily_option_bars(), gate_study(), gated(), jump_share(), main(), maxdd() (+16 more)

### Community 14 - "ui.py"
Cohesion: 0.07
Nodes (24): Code, account_box(), alerts_box(), asset(), color(), day_color(), disclaimer(), fetch_all() (+16 more)

### Community 15 - "nq_lab.py"
Cohesion: 0.12
Nodes (28): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+20 more)

### Community 16 - "live.py"
Cohesion: 0.09
Nodes (21): all_symbols(), search(), sp500_table(), universe(), breakout_today(), dive_zone_latest(), dive_zone_misses(), dive_zone_walk_forward() (+13 more)

### Community 17 - "ttl_cache"
Cohesion: 0.09
Nodes (20): run_forecast(), lab_walk_forward(), alpaca_daily(), analyst_data(), load(), earnings_history(), financials(), history() (+12 more)

### Community 18 - "alerts.py"
Cohesion: 0.09
Nodes (24): compose(), holding_exits(), new_topic(), portfolio_threat(), run(), send(), shark_line(), signal_lines() (+16 more)

### Community 19 - "bs_price"
Cohesion: 0.10
Nodes (15): bs_delta(), bs_price(), fit_smile(), implied_vol(), Surface, calibrate(), check_fit(), fit_real_smiles() (+7 more)

### Community 20 - "test_core.py"
Cohesion: 0.06
Nodes (24): _intraday_ttl(), forward_growth(), _earn_table(), _panel(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_drawdown_simple(), test_earnings_factors_use_only_past_reports() (+16 more)

### Community 21 - "sharpe_lab.py"
Cohesion: 0.11
Nodes (22): both(), cost_of(), fear_day_long(), _hold(), ibs_basket(), inverse_vol_blend(), load(), main() (+14 more)

### Community 22 - "store.py"
Cohesion: 0.11
Nodes (22): record(), app_load(), app_save(), auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), creator_emails() (+14 more)

### Community 23 - "nq_regimes.py"
Cohesion: 0.11
Nodes (19): evaluate(), swing_returns(), _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix() (+11 more)

### Community 24 - "day_night.py"
Cohesion: 0.11
Nodes (18): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+10 more)

### Community 25 - "factors.py"
Cohesion: 0.10
Nodes (22): backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical() (+14 more)

### Community 26 - "indicators.py"
Cohesion: 0.13
Nodes (20): build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema(), macd() (+12 more)

### Community 27 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 28 - "leader_dip.py"
Cohesion: 0.11
Nodes (16): dive_zone_status(), 2. The live scan matches the backtest, bundled_misses(), drop_recent_misses(), latest(), missed_recently(), misses_from_histories(), percentile_against() (+8 more)

### Community 29 - "streamlit"
Cohesion: 0.17
Nodes (24): backtest_summary(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_backtest() (+16 more)

### Community 30 - "infos"
Cohesion: 0.09
Nodes (17): index_panel(), market_beta(), peer_table(), sector_view(), shock_profile(), _shock_profile(), stock_ratings(), zone_study() (+9 more)

### Community 31 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 32 - "jump_lab.py"
Cohesion: 0.11
Nodes (17): download(), surface(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions(), implied_vol() (+9 more)

### Community 33 - "tests.yml"
Cohesion: 0.07
Nodes (29): concurrency, cancel-in-progress, group, if, runs-on, steps, timeout-minutes, jobs (+21 more)

### Community 34 - "options_lab.py"
Cohesion: 0.14
Nodes (17): smile_iv(), stock_bars(), build_days(), context(), day_snapshot(), grade(), iron_condor(), iron_fly() (+9 more)

### Community 35 - "gex.py"
Cohesion: 0.11
Nodes (13): by_band(), forecast_r2(), main(), band(), band_table(), outlook(), stats(), table() (+5 more)

### Community 36 - "catalysts.py"
Cohesion: 0.11
Nodes (17): _col(), core_long_checklist(), core_long_screen(), earnings_beat_flag(), earnings_summary(), filing_change(), insider_summary(), revision_balance() (+9 more)

### Community 37 - "sharkfin/speculation.py"
Cohesion: 0.10
Nodes (18): Play, radar(), stage(), stage_history(), stats(), Theme, user_theme(), test_speculation_stage_history_uses_only_past_prices() (+10 more)

### Community 38 - "test_leaks.py"
Cohesion: 0.09
Nodes (13): daily_cash(), panel_adx(), panel_atr(), run(), stats(), test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day(), offline() (+5 more)

### Community 39 - "bracket"
Cohesion: 0.15
Nodes (17): bollinger_fade(), bracket(), Day, _day(), day_long_only(), ema_cross_5m(), _ema_rows(), _filter() (+9 more)

### Community 40 - "re"
Cohesion: 0.11
Nodes (17): clean_text(), new_sentences(), _sentences(), voice_box(), brief_text(), last2(), _clean(), Command (+9 more)

### Community 41 - "load"
Cohesion: 0.09
Nodes (15): catalogue(), main(), atr(), deflated_sharpe(), fetch(), first_usable(), _folds_beating_cash(), intraday_frames() (+7 more)

### Community 42 - "DataFrame"
Cohesion: 0.10
Nodes (16): alpaca_bars(), _earnings_fresh(), _earnings_from_disk(), _earnings_to_disk(), important_filings(), intraday_bars(), latest_trade(), _parse_spells() (+8 more)

### Community 43 - "download_prices"
Cohesion: 0.10
Nodes (14): _gex(), _mood(), get_universe(), load_scan(), rated(), scan(), scan_data(), sector_ratings() (+6 more)

### Community 44 - "catalysts_view"
Cohesion: 0.11
Nodes (19): catalysts_view(), _filings(), render(), _tone_line(), compact_frame(), esc(), _finite(), fmt_big() (+11 more)

### Community 45 - "3. Results"
Cohesion: 0.07
Nodes (26): 1. What actually changes on Sunday Dec 6, 23-Hour Trading: Where the Edges Are (and Where They Aren't), 2. Data and the honesty rules, 3.10 S&P 500 "overnight winners" keep winning overnight, 3.11 Leveraged ETFs at night, 3.1 Nights carry the market (daily, 1993-2026), 3.2 Where inside the night the money is made (hourly, 2016-2026), 3.3 Can you harvest it? (+18 more)

### Community 46 - "nq_gex_plays.py"
Cohesion: 0.14
Nodes (16): bs(), _call_wall_fade(), _days(), fly_trades(), value(), move_vs_implied(), _neg_gamma_breakout(), _opex_fly() (+8 more)

### Community 47 - "fakes.py"
Cohesion: 0.14
Nodes (20): _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), gex_history(), history(), info() (+12 more)

### Community 48 - "sharkfin/playbook.py"
Cohesion: 0.16
Nodes (14): best_weights(), correlations(), drawdowns(), _grid(), growth(), health(), load(), mix() (+6 more)

### Community 49 - "test_app.py"
Cohesion: 0.15
Nodes (19): offline(), _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_page_renders() (+11 more)

### Community 50 - "sharkfin/__init__.py"
Cohesion: 0.09
Nodes (9): gex_line(), stat(), tile(), pct(), stage_pill(), updown(), checklist(), h() (+1 more)

### Community 51 - "Sign-in and private portfolios: setup"
Cohesion: 0.08
Nodes (21): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level, 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes) (+13 more)

### Community 52 - "walkforward.py"
Cohesion: 0.12
Nodes (12): gate_grid(), _day(), Fold, folds(), grid(), _neighbours(), pick(), run() (+4 more)

### Community 53 - "swing_options_lab.py"
Cohesion: 0.14
Nodes (13): breakout_calls(), classify(), folder_daily(), hedge_study(), hold_return(), load(), main(), pair_signals() (+5 more)

### Community 54 - "sentiment.py"
Cohesion: 0.14
Nodes (13): aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise(), label(), rank_articles() (+5 more)

### Community 55 - "Round-the-Clock Markets and Early News: What's Real (Round 2)"
Cohesion: 0.08
Nodes (23): 1. Is 23-hour stock trading actually changing anything?, 2.1 Crypto, the market that never closes (BTC and ETH hourly, 2021 to Dec 2026), 2.2 Bitcoin ETF and crypto stocks: hold them at night, not in the day, 2.3 Does the crypto-stock open price bitcoin's night correctly?, 2.4 Bitcoin ETF vs bitcoin on Blue Ocean at night (Sep 2024 to Dec 2026), 2.5 Overseas chip results while the US sleeps (ASML ~1 am ET, TSMC ~2 am ET, 2021-2026), 2.6 After-hours earnings, out of sample, 2. New round-the-clock strategy tests (+15 more)

### Community 56 - "pandas"
Cohesion: 0.18
Nodes (18): pit_sector(), _bars(), test_btc_at_uses_closed_hourly_bars(), test_changing_later_prices_does_not_change_the_signal(), test_entry_is_at_or_after_signal_time(), test_price_at_uses_only_bars_that_ended(), test_segments_cover_every_hour_once(), closes() (+10 more)

### Community 57 - "implied_ui.py"
Cohesion: 0.17
Nodes (14): density_chart(), _expiry_label(), fear_animation(), fear_data(), _fear_files(), history_chart(), live_grid(), odds_check_text() (+6 more)

### Community 58 - "test_store.py"
Cohesion: 0.14
Nodes (13): Identity, load(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises(), test_cloud_round_trip(), get(), post() (+5 more)

### Community 59 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 60 - "Neat"
Cohesion: 0.17
Nodes (6): Config, Conn, Innovations, Neat, Node, test_neat_learns_a_product_rule_and_stays_acyclic()

### Community 61 - "today_view"
Cohesion: 0.16
Nodes (10): today_view(), breadth(), _clean_title(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret() (+2 more)

### Community 62 - "math"
Cohesion: 0.17
Nodes (11): fit_merton(), nll(), merton_logpdf(), merton_cdf(), mood_frame(), mood_study(), normal_cdf(), series() (+3 more)

### Community 63 - "pytest"
Cohesion: 0.16
Nodes (13): cut(), test_fear_map_files_are_consistent(), _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result(), test_day_trades_decide_each_bar_from_earlier_bars_only() (+5 more)

### Community 64 - "jumps.py"
Cohesion: 0.14
Nodes (9): bell_cdf(), cdf(), fair_vol(), fit(), market_mood(), mood_label(), shock_profile(), test_app_shock_profile_and_mood_are_sane() (+1 more)

### Community 65 - "allhours_data.py"
Cohesion: 0.17
Nodes (10): crypto_bars(), earnings_dates(), fetch(), earn_bars(), first_nights_job(), _per_symbol(), sec_8k_times(), sec_cik_map() (+2 more)

### Community 66 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 67 - "fear_map_build.py"
Cohesion: 0.16
Nodes (10): _get(), _hdr(), main(), monthly_expiries(), occ(), option_bars(), rate(), stock() (+2 more)

### Community 68 - "sys"
Cohesion: 0.15
Nodes (12): _at(), drift_call(), event_rows(), grade(), _leg(), main(), summarise(), add() (+4 more)

### Community 69 - "breakout_rider.py"
Cohesion: 0.19
Nodes (9): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+1 more)

### Community 70 - "neat_core.py"
Cohesion: 0.14
Nodes (9): genome_json(), activate(), describe(), expr(), Genome, safe_fitness(), topo_order(), visit() (+1 more)

### Community 71 - "test_audit.py"
Cohesion: 0.15
Nodes (9): _bought_by(), _panel(), _scramble_after(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_broken_price_feeds_are_dropped_but_real_crashes_are_kept(), test_dive_zone_backtest_is_blind_to_later_prices(), test_earnings_miss_check_is_blind_to_later_reports(), test_every_signal_is_the_same_with_the_future_cut_off() (+1 more)

### Community 72 - "NQ strategy lab: results (October 2026)"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 73 - "overnight_data.py"
Cohesion: 0.20
Nodes (9): bars_cached(), one(), fetch(), news(), quote_samples(), sp500_job(), spread_job(), yahoo_daily() (+1 more)

### Community 74 - "ai.py"
Cohesion: 0.16
Nodes (9): api_key(), available(), _default(), rules_from_text(), _rules_schema(), stream_answer(), stream_report(), to_strategy() (+1 more)

### Community 75 - "strategy_lab.py"
Cohesion: 0.21
Nodes (10): _add(), basket_card(), build_tab(), condition_rows(), _load(), multi_run(), _remove(), rules_key() (+2 more)

### Community 76 - "Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)"
Cohesion: 0.12
Nodes (16): 1. The NEAT engine (`research/neat_core.py`), 2. What evolution found, 3. Merton jump-diffusion (`research/jump_lab.py`), A+ and B+: with VIX term structure and jump features as inputs, A. ETF timing from raw bars: no edge, B. Stock stat-arb from raw bars: no better than noise, C. Evolved exposure overlay for Dive Zone and Breakout Rider: failed, Code and files (+8 more)

### Community 77 - "br_backtest"
Cohesion: 0.14
Nodes (9): br_backtest(), last_years(), tbill_yields(), _treasury(), treasury_yields(), ttm(), yahoo_period(), _checks() (+1 more)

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
Cohesion: 0.18
Nodes (8): _align(), _band(), regime(), sector_returns(), walk_forward(), evaluate(), _with_benchmarks(), test_regime_band_and_switch()

### Community 82 - "screenshot_import.py"
Cohesion: 0.21
Nodes (7): claude_positions(), clean_rows(), _json_array(), parse_positions(), _to_float(), test_claude_reply_is_cleaned(), test_parse_positions_one_line_and_two_line_layouts()

### Community 83 - "time"
Cohesion: 0.19
Nodes (5): reload_changed_sharkfin(), _get(), option_bars(), chunk(), _alpaca_get()

### Community 84 - "neuro_lab.py"
Cohesion: 0.24
Nodes (6): evolve(), _fit(), load_px(), sharpe(), StatArbTask, stats_of()

### Community 85 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 86 - "The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)"
Cohesion: 0.15
Nodes (12): 1. Stocks and ETFs: nothing reaches 2, 2. Black-Scholes and the implied-vol surface, 3. Twenty years of S&P premium selling (model, checked above), 4. Same-day (0DTE) QQQ and SPY: the one near-2 result, 5. Earnings options (821 real reports, 77 stocks), 6. Our own signals, traded with options (real prices, 2024-2026), Data, Files (+4 more)

### Community 87 - "frontier_build.py"
Cohesion: 0.23
Nodes (6): evolve_all(), _genome(), original_s1(), original_s2(), publish(), tag_of()

### Community 88 - "backtest"
Cohesion: 0.21
Nodes (8): sma(), backtest(), follow_up(), market_on(), _members(), signal_frames(), test_leader_dip_backtest_fills_limits_and_exits(), test_leader_dip_follow_up()

### Community 89 - "test_voice_import.py"
Cohesion: 0.15
Nodes (4): ocr_text(), offline(), test_oversized_image_refused_before_decoding(), test_parse()

### Community 90 - "Options for swing trades: strong plays, hedges and news (Nov 2026)"
Cohesion: 0.17
Nodes (11): 1. Breakout Rider with calls: the "strong play" version, 2. After a big news day, sell a put instead of buying, 3. Hedges: when they're worth it, Files, Follow-up: how often the two app strategies trade, and what options and hedges do to them, How often they trade (2006-2026 backtests), If you only want a couple of things to watch, Options for swing trades: strong plays, hedges and news (Nov 2026) (+3 more)

### Community 91 - "pathlib"
Cohesion: 0.21
Nodes (4): make_ohlcv(), ohlcv(), price_panel(), _saved_results_per_test()

### Community 92 - "download"
Cohesion: 0.18
Nodes (6): prices(), download(), get(), turnaround_events(), sp500_ever(), all_tickers()

### Community 93 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.18
Nodes (9): 1. Look-ahead: none found, 3. A cash-timing shortcut in the engine (fixed: see section 8), 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026 (+1 more)

### Community 94 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 95 - "tracking.py"
Cohesion: 0.22
Nodes (4): latest_shark_month(), history(), performance(), record()

### Community 96 - "targets.py"
Cohesion: 0.27
Nodes (5): entry_range(), _ok(), price_target(), rsi_pullback_price(), test_price_target_is_the_analyst_consensus()

### Community 97 - "cached"
Cohesion: 0.38
Nodes (9): _copy(), _is_empty(), deco(), cached(), from_disk(), key_of(), load(), wrapper() (+1 more)

### Community 98 - "dataclasses"
Cohesion: 0.31
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 99 - "Product decisions (Dec 23 2026)"
Cohesion: 0.20
Nodes (9): Data and platform, Design and process, Forecasts, Market Dashboard, Product decisions (Dec 23 2026), Research (was Research and Valuation), Strategy Lab, News, Radar, Portfolio, Alerts, Strategy Playbook and backtesting (+1 more)

### Community 100 - "alpaca_bars"
Cohesion: 0.27
Nodes (6): event_windows(), one(), entry_spreads(), alpaca_bars(), _get(), _session()

### Community 101 - "raw_features"
Cohesion: 0.31
Nodes (3): market_features(), raw_features(), to_cube()

### Community 102 - "day_view"
Cohesion: 0.31
Nodes (5): opex_days(), opex_week(), evaluate(), day_view(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

### Community 103 - "html"
Cohesion: 0.25
Nodes (4): header(), kv(), missing(), tip()

### Community 104 - "gex_history"
Cohesion: 0.29
Nodes (5): Data and timing, GEX next to the VIX (Dec 27 2026), Results (S&P 500, May 2012 - Dec 23 2026), Where it is used, gex_history()

### Community 105 - "Options odds and the fear map"
Cohesion: 0.29
Nodes (6): Did the odds hold up?, Fear map, How it is computed, Options odds and the fear map, The idea in one breath, What it is not

### Community 106 - "options_triggers.py"
Cohesion: 0.43
Nodes (3): main(), replay(), summary()

### Community 110 - "Strategy check, Dec 19 2026"
Cohesion: 0.40
Nodes (4): Breakout Rider without hindsight, Fresh data, Strategy check, Dec 19 2026, Twelve ideas, rules fixed before seeing results

### Community 111 - ".mcp.json"
Cohesion: 0.50
Nodes (3): alphavantage, context7, firecrawl

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Code` connect `ui.py` to `Sign-in and private portfolios: setup`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `builder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.058823529411764705 - nodes in this community are weakly interconnected._
- **Why does `Sign-in and private portfolios: setup` connect `Sign-in and private portfolios: setup` to `ui.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `forecasting.py` be split into smaller, more focused modules?**
  _Cohesion score 0.055288461538461536 - nodes in this community are weakly interconnected._
- **Why does `spread_job()` connect `overnight_data.py` to `3. Results`, `pandas`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `implied.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06547619047619048 - nodes in this community are weakly interconnected._
- **Should `test_decisions.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06397306397306397 - nodes in this community are weakly interconnected._