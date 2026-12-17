# Index Exotics Pricer

A Python program that figures out what complicated stock market bets on the S&P 500 are worth today. It simulates thousands of possible futures for the market and averages what each bet pays.

## What it does

- Downloads live S&P 500 prices and interest rates from the Federal Reserve (FRED)
- Simulates 20,000 possible paths the S&P 500 could take over the next few years
- Prices six kinds of options, from simple calls and puts to an autocallable note, a product banks sell to investors
- Measures risk: how much each price changes if the market or its volatility moves

## Sample output

```
Trade                    Price     Delta       Gamma      Vega
--------------------------------------------------------------
ATM call                532.14    0.6036    0.000349     26.79
95% put                 192.64   -0.2683    0.000315     22.94
Up-and-out 120%         153.11    0.0314   -0.000040    -13.52
Asian call              300.61    0.5677    0.000636     15.66
Digital 105%             40.61    0.0339   -0.000019      0.08
3y autocall             101.49    0.0044    0.000002     -0.38
```

## How I checked it

For simple options there's an exact formula (Black-Scholes). My simulation matches it within its margin of error, so I trust the same engine for the complicated products that have no formula. I also checked rules every correct price must follow, like a "knock-in" plus a "knock-out" option adding up exactly to a plain one. Run `python pricer.py` to see every check pass.

## How to run it

1. `pip install numpy requests`
2. Get a free API key at [fred.stlouisfed.org](https://fred.stlouisfed.org) and save it with `setx FRED_API_KEY "your-key"`
3. `python main.py`

## Limitations

The model assumes volatility stays constant. Real markets don't work that way, so banks use more advanced models.