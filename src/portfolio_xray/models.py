from dataclasses import dataclass

@dataclass
class Holding:
    ticker : str
    quantity : float
    buy_price : float
    buy_date : str
    id: int | None = None

    def __str__(self):
        return (f"ticker: {self.ticker}, quantity: {self.quantity}, buy price: {self.buy_price}, date: {self.buy_date}")



