"""BlackbaudFinancialEdge entry point."""

from __future__ import annotations

from tap_blackbaud_financial_edge.tap import TapBlackbaudFinancialEdge

TapBlackbaudFinancialEdge.cli()
