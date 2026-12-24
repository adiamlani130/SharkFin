"""Nightly check that SharkFin's free data sources still answer in the shape the app expects.

    python -m sharkfin.datacheck

Makes about ten small requests (Yahoo prices, company data and earnings for one stock, the S&P 500 list, Treasury
yields) and exits non-zero if any comes back empty or malformed, so a source that changed shows up as a failed GitHub
Action the morning after instead of a broken page.
"""
from __future__ import annotations

import sys

from sharkfin import data


def _checks():
    yield "Yahoo daily prices (SPY)", lambda: len(data.history("SPY", "1mo")) >= 10
    yield "Yahoo batch prices", lambda: data.download_prices(("AAPL", "MSFT", "JPM"), "1mo").notna().sum().min() >= 10
    yield "Yahoo company data (AAPL)", lambda: bool(data.info("AAPL").get("marketCap"))
    yield "Yahoo earnings dates (AAPL)", lambda: len(data.earnings_history("AAPL")) >= 4
    yield "S&P 500 member list", lambda: len(data.sp500_table()) >= 490
    yield "Treasury yields", lambda: not data.treasury_yields().empty


def main() -> int:
    failed = 0
    for name, check in _checks():
        try:
            ok = bool(check())
        except Exception as e:  # noqa: BLE001 - any failure is a failed check
            ok, name = False, f"{name} ({type(e).__name__}: {e})"
        failed += not ok
        print(("ok    " if ok else "FAIL  ") + name)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
