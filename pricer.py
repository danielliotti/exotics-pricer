import math
from simulation import simulate_paths
import numpy as np
from market import MarketData

def monte_carlo_price(product, market, num_paths, steps_per_year, seed):
    """
    Prices a product by averaging its discounted payoff over simulated paths

    Args:
        product (Option): Any product object
        market (MarketData): Market inputs
        num_paths (int): Number of paths to simulate
        steps_per_year (int): Time steps per year in each path
        seed (int): Random seed so results repeat exactly

    Returns:
        Price and standard error as floats
    """

    steps = max(1, int(steps_per_year * product.expiry))
    paths = simulate_paths(market, product.expiry, num_paths, steps, seed)

    # Collect the discounted payoff of every path
    payoffs = []
    for path in paths:
        payoffs.append(product.discounted_payoff(path, market.rate))

    price = float(np.mean(payoffs))
    std_error = float(np.std(payoffs) / math.sqrt(num_paths))
    return price, std_error

def normal_cdf(x):
    """
    Probability that a standard normal number is below x

    Args:
        x (float): Any number

    Returns:
        Probability between 0 and 1
    """
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

def black_scholes_call(market, strike, expiry):
    """
    Exact price of a European call option

    Args:
        market (MarketData): Market inputs
        strike (float): Strike level
        expiry (float): Years until expiry

    Returns:
        Exact call price
    """
    S = market.spot
    K = strike
    T = expiry
    r = market.rate
    q = market.div_yield
    vol = market.vol

    vol_sqrt_t = vol * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * vol ** 2) * T) / vol_sqrt_t
    d2 = d1 - vol_sqrt_t

    return S * math.exp(-q * T) * normal_cdf(d1) - K * math.exp(-r * T) * normal_cdf(d2)

def compute_greeks(product, market, num_paths, steps_per_year, seed):
    """
    Computes price, delta, gamma and vega by bumping inputs and repricing

    Args:
        product (Option): Any product object
        market (MarketData): Market inputs
        num_paths (int): Number of paths to simulate
        steps_per_year (int): Time steps per year in each path
        seed (int): Random seed (the SAME seed is used for every reprice)

    Returns:
        Dictionary with keys "price", "delta", "gamma", "vega"
    """
    bump = 0.01 * market.spot

    # Same market with spot nudged up and down by 1%
    up_market = MarketData(market.spot + bump, market.vol, market.rate, market.div_yield)
    down_market = MarketData(market.spot - bump, market.vol, market.rate, market.div_yield)
    vol_market = MarketData(market.spot, market.vol + 0.01, market.rate, market.div_yield)

    price, _ = monte_carlo_price(product, market, num_paths, steps_per_year, seed)
    price_up, _ = monte_carlo_price(product, up_market, num_paths, steps_per_year, seed)
    price_down, _ = monte_carlo_price(product, down_market, num_paths, steps_per_year, seed)
    price_vol, _ = monte_carlo_price(product, vol_market, num_paths, steps_per_year, seed)

    delta = (price_up - price_down) / (2 * bump)
    gamma = (price_up - 2 * price + price_down) / bump ** 2
    vega = price_vol - price

    return {"price": price, "delta": delta, "gamma": gamma, "vega": vega}

if __name__ == "__main__":
    from market import MarketData
    from products import EuropeanCall, EuropeanPut, BarrierOption, AsianCall, DigitalCall, Autocallable

    market = MarketData(5000, 0.20, 0.04, 0.013)
    call = EuropeanCall("T001", strike=5000, expiry=1.0)

    price, std_error = monte_carlo_price(call, market, 20000, 52, 2008)

    low = price - 1.96 * std_error
    high = price + 1.96 * std_error
    print(f"20,000 paths: {price:.2f}  (95% range: {low:.2f} to {high:.2f})")

    bs_price = black_scholes_call(market, call.strike, call.expiry)
    print(f"Black-Scholes: {bs_price:.2f}")
    print("PASS" if low <= bs_price <= high else "FAIL")

    knock_in = BarrierOption("T002", 5000, 1.0, 6000, "up", "in")
    knock_out = BarrierOption("T003", 5000, 1.0, 6000, "up", "out")

    in_price, in_error = monte_carlo_price(knock_in, market, 20000, 52, 2008)
    out_price, out_error = monte_carlo_price(knock_out, market, 20000, 52, 2008)

    print(f"Up-and-in:  {in_price:.2f}")
    print(f"Up-and-out: {out_price:.2f}")
    print(f"In + out:   {in_price + out_price:.2f}  (call: {price:.2f})")
    print("PASS" if abs(in_price + out_price - price) < 1e-6 else "FAIL")

    put = EuropeanPut("T004", strike=5000, expiry=1.0)
    put_price, put_error = monte_carlo_price(put, market, 20000, 52, 2008)
    print(f"Put: {put_price:.2f}")

    # Put-call parity: call - put should equal S*e^(-qT) - K*e^(-rT)
    parity = market.spot * math.exp(-market.div_yield * 1.0) - 5000 * math.exp(-market.rate * 1.0)
    print(f"Call - put: {price - put_price:.2f}  (parity: {parity:.2f})")
    print("PASS" if abs((price - put_price) - parity) < 2 * std_error else "FAIL")

    asian = AsianCall("T005", strike=5000, expiry=1.0)
    asian_price, asian_error = monte_carlo_price(asian, market, 20000, 52, 2008)
    print(f"Asian call: {asian_price:.2f}  (European call: {price:.2f})")
    print("PASS" if asian_price < price else "FAIL")

    digital = DigitalCall("T006", strike=5000, expiry=1.0, cash=100)
    digital_price, digital_error = monte_carlo_price(digital, market, 20000, 52, 2008)
    max_value = 100 * math.exp(-market.rate * 1.0)
    print(f"Digital: {digital_price:.2f}  (must be between 0 and {max_value:.2f})")
    print("PASS" if 0 <= digital_price <= max_value else "FAIL")

    # Autocallable: 3 years, 10% coupon, calls at 100%, protection at 60%
    note = Autocallable("T007", 3.0, 0.10, 1.0, 0.6, 100, 5000)
    note_price, note_error = monte_carlo_price(note, market, 20000, 52, 2008)
    print(f"Autocallable: {note_price:.2f} +/- {note_error:.2f}")

    # Almost no volatility so index drifts up. Must call at year 1
    calm_market = MarketData(5000, 0.0001, 0.04, 0.013)
    calm_price, calm_error = monte_carlo_price(note, calm_market, 20000, 52, 2008)
    expected = 100 * 1.10 * math.exp(-0.04 * 1)
    print(f"Calm market: {calm_price:.2f}  (expected: {expected:.2f})")
    print("PASS" if abs(calm_price - expected) < 0.01 else "FAIL")

    greeks = compute_greeks(call, market, 20000, 52, 2008)
    print(f"Call delta: {greeks['delta']:.4f}  gamma: {greeks['gamma']:.6f}  vega: {greeks['vega']:.2f}")

    note_greeks = compute_greeks(note, market, 20000, 52, 2008)
    print(f"Autocallable delta: {note_greeks['delta']:.4f}  gamma: {note_greeks['gamma']:.6f}  vega: {note_greeks['vega']:.2f}")
