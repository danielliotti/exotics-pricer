import numpy as np
from market import MarketData

def simulate_paths(market, expiry, num_paths,steps, seed):
    """
    Simulates many paths at once

    Args:
        market (MarketData): Market inputs
        expiry (float): Years until the product ends
        num_paths (int): How many paths to simulate
        steps (int): Time steps per path
        seed (int): Random seed so results repeat exactly

    Returns:
        2D numpy array, one row per path, shape (num_paths, steps + 1)
    """
    rng = np.random.default_rng(seed)
    dt = expiry / steps
    drift = (market.rate - market.div_yield - 0.5 * market.vol ** 2) * dt
    shock_size = market.vol * np.sqrt(dt)

    # One random number for every path and every step
    z = rng.standard_normal((num_paths, steps))

    log_steps = drift + shock_size * z
    running_total = np.cumsum(log_steps, axis=1)
    levels = market.spot * np.exp(running_total)

    start = np.full((num_paths, 1), market.spot)
    return np.hstack([start, levels])

if __name__ == "__main__":
    market = MarketData(5000, 0.20, 0.04, 0.013)
    paths = simulate_paths(market, expiry=1, num_paths=5, steps=10, seed=2008)

    print(market)
    print(paths)
    print(paths.shape)