import os
import requests

class MarketData:
    """
    Holds the market inputs needed to price any product
    """

    def __init__(self, spot, vol, rate, div_yield):
        """
        Args:
            spot (float): Index level today
            vol (float): Yearly volatility as a decimal
            rate (float): Risk-free interest rate as a decimal
            div_yield (float): Dividend yield as a decimal
        """
        self.spot = spot
        self.vol = vol
        self.rate = rate
        self.div_yield = div_yield

    def __str__(self):
        """
        Returns:
             Readable summary of the market inputs
        """
        return(
            f"Spot Price: {self.spot:.2f}\n"
            f"Volatility: {self.vol * 100:.2f}%\n"
            f"Risk-Free Rate: {self.rate * 100:.2f}%\n"
            f"Dividend Yield: {self.div_yield * 100:.2f}%"
        )

fred_url = "https://api.stlouisfed.org/fred/series/observations"

def download_series(series_id):
    """
    Downloads one data series from FRED

    Args:
        series_id (str): FRED series code, like "SP500"

    Returns:
        List of (date, value) pairs, oldest first, skipping missing days
    """
    api_key = os.environ.get("FRED_API_KEY")
    params = {"series_id": series_id, "api_key": api_key, "file_type": "json"}

    response = requests.get(fred_url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    results = []

    # Each observation looks like {"date": "2026-12-15", "value": "6812.34"}
    for obs in data["observations"]:
        if obs["value"] == ".":
            continue
        results.append((obs["date"], float(obs["value"])))

    return results

if __name__ == "__main__":
    prices = download_series("SP500")
    print(len(prices))
    print(prices[-5:])