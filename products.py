import math
import numpy as np

class Option:
    """
    Base class for every product. Subclasses override payoff()
    """

    def __init__(self, trade_id, strike, expiry):
        """
        Args:
            trade_id (str): Name of the trade
            strike (float): Strike level
            expiry (float): Years until the product ends
        """
        self.trade_id = trade_id
        self.strike = strike
        self.expiry = expiry

    def payoff(self, path):
        """
        Args:
            path (numpy array): Index levels from today to expiry

        Returns:
            Amount the product pays at expiry
        """
        raise NotImplementedError("Each product must define its own payoff.")

    def discounted_payoff(self, path, rate):
        """
        Converts the payoff into today's money

        Args:
            path (numpy array): One path (1D)
            rate (float): Risk-free rate

        Returns:
            Payoff discounted back to today
        """
        return self.payoff(path) * math.exp(-rate * self.expiry)

class EuropeanCall(Option):
    """
    Pays the amount the index finishes above the strike
    """

    def payoff(self, path):
        final = path[...,-1]
        return np.maximum(final - self.strike, 0)

class EuropeanPut(Option):
    """
    Pays the amount index finishes below the strike
    """

    def payoff(self, path):
        """
        Args:
            path (numpy array): One path (1D), or many paths, one per row (2D)

        Returns:
            Amount the put pays at expiry
        """
        final = path[...,-1]
        return np.maximum(self.strike - final, 0)

class BarrierOption(Option):
    """
    Call that turns on or off if the index touches a barrier level
    """

    def __init__(self, trade_id, strike, expiry, barrier, direction, kind):
        """
        Args:
            trade_id (str): Name of the trade
            strike (float): Strike level
            expiry (float): Years until the product ends
            barrier (float): The tripwire level
            direction (str): "up" or "down"
            kind (str) "in" or "out"
        """
        self.trade_id = trade_id
        self.strike = strike
        self.expiry = expiry
        self.barrier = barrier
        self.direction = direction
        self.kind = kind

    def payoff(self, path):
        """
        Args:
            path (numpy array): One path per row

        Returns:
            Call payoff if the barrier condition is met
        """
        # Checks if path ever reaches the barrier
        if self.direction == "up":
            touched = path.max(axis = -1) >= self.barrier
        else:
            touched = path.min(axis = -1) <= self.barrier

        call_payoff = np.maximum(path[...,-1] - self.strike, 0)

        if self.kind == "out":
            return call_payoff * ~touched
        return call_payoff * touched

class AsianCall(Option):
    """
    Pays the amount the average index level finishes above the strike
    """

    def payoff(self, path):
        """
        Args:
            path (numpy array): One path (1D), or many paths, one per row (2D)

        Returns:
            Amount the asian call pays at expiry
        """
        average = path[..., 1:].mean(axis=-1)
        return np.maximum(average - self.strike, 0)

class DigitalCall(Option):
    """
    Pays a fixed cash amount if the index finishes above the strike
    """

    def __init__(self, trade_id, strike, expiry, cash):
        """
        Args:
            trade_id (str): Name of the trade
            strike (float): Strike level
            expiry (float): Years until the product ends
            cash (float): Amount paid if the index finishes above the strike
        """
        super().__init__(trade_id, strike, expiry)
        self.cash = cash

    def payoff(self, path):
        """
        Args:
            path (numpy array): One path (1D), or many paths, one per row (2D)

        Returns:
            Cash amount if the index finishes above the strike, otherwise 0
        """
        final = path[..., -1]
        return self.cash * (final > self.strike)

class Autocallable(Option):
    """
    Note that pays back early with a coupon if the index is at or above
    its starting level on a yearly check date
    """

    def __init__(self, trade_id, expiry, coupon, autocall_level, protection, notional, initial_level):
        """
        Args:
            trade_id (str): Name of the trade
            expiry (float): Years until the note ends (whole years)
            coupon (float): Coupon per year, as a decimal (0.10 = 10%)
            autocall_level (float): Calls if index / initial >= this (1.0 = 100%)
            protection (float): Capital is safe if index / initial >= this (0.6 = 60%)
            notional (float): Amount invested
            initial_level (float): Index level locked in on the trade date
        """
        super().__init__(trade_id, initial_level, expiry)
        self.coupon = coupon
        self.autocall_level = autocall_level
        self.protection = protection
        self.notional = notional
        self.initial_level = initial_level

    def discounted_payoff(self, path, rate):
        """
        Args:
            path (numpy array): One path (1D)
            rate (float): Risk-free rate

        Returns:
            What the note pays, discounted from WHEN it pays
        """
        start = self.initial_level
        steps = len(path) - 1
        num_years = int(self.expiry)
        called = False
        result = 0
        year = 1

        # Check each yearly date until the note is called
        while not called and year <= num_years:
            index = round(year * steps / self.expiry)
            level = path[index] / start
            if level >= self.autocall_level:
                result = self.notional * (1 + self.coupon * year) * math.exp(-rate * year)
                called = True
            year += 1

        # Never called: capital back if above protection, otherwise lose the drop
        if not called:
            final_level = path[-1] / start
            if final_level >= self.protection:
                result = self.notional * math.exp(-rate * self.expiry)
            else:
                result = self.notional * final_level * math.exp(-rate * self.expiry)

        return result


if __name__ == "__main__":
    from market import MarketData
    from simulation import simulate_paths

    market = MarketData(5000, 0.20, 0.04, 0.013)
    paths = simulate_paths(market, expiry=1, num_paths=5, steps=10, seed=2008)

    call = EuropeanCall("T001", strike=5000, expiry=1.0)

    for path in paths:
        print(f"{path[-1]:.2f}, {call.payoff(path):.2f}")
