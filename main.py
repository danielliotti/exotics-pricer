"""
Author:     DANIEL LIOTTI
Date:       12/17/2026
Project:    Index Exotics Pricer

Prices a book of index options and exotic products on live S&P 500
market data from FRED, using Monte Carlo simulation, and prints each
trade's price and Greeks.
"""

from market import live_market, download_series
from pricer import compute_greeks
from products import (EuropeanCall, EuropeanPut, BarrierOption, AsianCall, DigitalCall, Autocallable)

num_paths = 20000
steps_per_year = 52
seed = 2008

def build_trades(spot):
    """
    Creates the book of trades, with strikes and barriers set relative to spot

    Args:
        spot (float): Today's index level

    Returns:
        List of product objects
    """
    return [
        EuropeanCall("ATM call", spot, 1.0),
        EuropeanPut("95% put", 0.95 * spot, 1.0),
        BarrierOption("Up-and-out 120%", spot, 1.0, 1.20 * spot, "up", "out"),
        AsianCall("Asian call", spot, 1.0),
        DigitalCall("Digital 105%", 1.05 * spot, 1.0, 100),
        Autocallable("3y autocall", 3.0, 0.10, 1.0, 0.6, 100, spot),
    ]

def print_report(trades, market):
    """
    Prices every trade and prints a table of price and Greeks

    Args:
        trades (list): Product objects to price
        market (MarketData): Market inputs
    """
    print(f"{'Trade':<20}{'Price':>10}{'Delta':>10}{'Gamma':>12}{'Vega':>10}")
    print("-" * 62)

    # Price each trade and print one row
    for trade in trades:
        greeks = compute_greeks(trade, market, num_paths, steps_per_year, seed)
        print(f"{trade.trade_id:<20}"
              f"{greeks['price']:>10.2f}"
              f"{greeks['delta']:>10.4f}"
              f"{greeks['gamma']:>12.6f}"
              f"{greeks['vega']:>10.2f}")

def main():
    """
    Runs the pricer on live market data
    """
    market = live_market()
    vix = download_series("VIXCLS")[-1][1]

    print("Live market (FRED)")
    print(market)
    print(f"VIX (implied vol): {vix:.2f}%")
    print()

    trades = build_trades(market.spot)
    print_report(trades, market)

if __name__ == "__main__":
    main()