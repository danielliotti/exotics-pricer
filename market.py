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