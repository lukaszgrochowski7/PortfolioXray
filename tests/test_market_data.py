import pandas as pd
import pytest
from portfolio_xray import market_data


class FakeIndex:
    """Udaje yf.Sector / yf.Industry: sektor rośnie o 10%, industry o 25%."""
    closes = {"technology": [100.0, 110.0], "semiconductors": [200.0, 250.0]}

    def __init__(self, key):
        self.key = key
        self.symbol = f"^FAKE-{key}"
        self.ticker = self

    def history(self, start):
        idx = pd.to_datetime(["2026-01-02", "2026-12-04"])
        return pd.DataFrame({"Close": self.closes[self.key]}, index=idx)


@pytest.fixture
def offline(monkeypatch):
    monkeypatch.setattr(market_data.yf, "Sector", FakeIndex)
    monkeypatch.setattr(market_data.yf, "Industry", FakeIndex)
    monkeypatch.setattr(market_data, "earliest_buy_date", lambda t: "2026-01-02")
    monkeypatch.setattr(market_data, "sector_rindustry",
                        lambda t: ("Technology", "Semiconductors"))


def test_sector_and_industry_returns(offline):
    result = market_data.sector_performance_since_buy("NVDA")

    assert result["sector_return_pct"] == pytest.approx(10.0)
    assert result["industry_return_pct"] == pytest.approx(25.0)
    assert result["industry_symbol"] == "^FAKE-semiconductors"
    assert result["end_date"] == "2026-12-04"


@pytest.mark.parametrize("name, key", [
    ("Technology", "technology"),
    ("Software - Application", "software-application"),
    ("Oil & Gas Integrated", "oil-gas-integrated"),
    ("Beverages - Non-Alcoholic", "beverages-non-alcoholic"),
])
def test_yahoo_key(name, key):
    assert market_data._yahoo_key(name) == key
