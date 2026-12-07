import pandas as pd
import pytest
from portfolio_xray.analysis import portfolio_sector_weights, compare_sectors


@pytest.fixture
def holdings():
    return pd.DataFrame({
        "ticker": ["AAPL", "MSFT", "XOM"],
        "quantity": [10, 5, 20],
        "buy_price": [150, 300, 100],
    })


SECTORS = {"AAPL": "Technology", "MSFT": "Technology", "XOM": "Energy"}


def test_weights_use_current_prices(holdings):
    prices = {"AAPL": 200, "MSFT": 400, "XOM": 100}  # 2000 + 2000 tech, 2000 energy
    weights = portfolio_sector_weights(holdings, SECTORS, prices)
    assert weights["Technology"] == pytest.approx(2 / 3)
    assert weights["Energy"] == pytest.approx(1 / 3)


def test_weights_fall_back_to_buy_price(holdings):
    prices = {"AAPL": 200, "MSFT": 400}  # brak XOM -> 20 * 100 = 2000
    weights = portfolio_sector_weights(holdings, SECTORS, prices)
    assert weights["Energy"] == pytest.approx(1 / 3)


def test_compare_sectors_includes_missing_sectors():
    portfolio = pd.Series({"Technology": 0.8, "Energy": 0.2})
    benchmark = {"Technology": 0.3, "Energy": 0.05, "Healthcare": 0.1}
    result = compare_sectors(portfolio, benchmark)

    assert result.loc["Technology", "diff"] == pytest.approx(0.5)
    assert result.loc["Healthcare", "portfolio"] == 0
    assert result.loc["Healthcare", "diff"] == pytest.approx(-0.1)
    assert result.index[0] == "Technology"  # posortowane od największego przeważenia
