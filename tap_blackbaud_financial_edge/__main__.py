"""BlackbaudFinancialEdge entry point."""

from __future__ import annotations

from tap_blackbaud_financial_edge.tap import TapBlackbaudFinancialEdge

if __name__ == "__main__":
    TapBlackbaudFinancialEdge.cli()
