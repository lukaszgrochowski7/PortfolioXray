"""Pobieranie danych rynkowych z yfinance. Tylko ten moduł łączy się z internetem."""

import yfinance as yf

# klucze z SPY funds_data (po znormalizowaniu) -> nazwy sektorów z .info["sector"]
SECTOR_NAMES = {
    "technology": "Technology",
    "financialservices": "Financial Services",
    "healthcare": "Healthcare",
    "consumercyclical": "Consumer Cyclical",
    "communicationservices": "Communication Services",
    "industrials": "Industrials",
    "consumerdefensive": "Consumer Defensive",
    "energy": "Energy",
    "utilities": "Utilities",
    "realestate": "Real Estate",
    "basicmaterials": "Basic Materials",
}

BENCHMARK_ETF = "SPY"  # ETF odwzorowujący S&P 500


def get_industry(ticker: str) -> tuple[str, str]:
    """Zwraca (sector, industry) dla podanego tickera."""
    info = yf.Ticker(ticker).info
    sector = info.get("sector") or "Unknown"
    industry = info.get("industry") or "Unknown"
    return sector, industry


def get_sector(ticker: str) -> str:
    return get_industry(ticker)[0]


def _sector_name(key: str) -> str:
    normalized = key.replace("_", "").replace(" ", "").lower()
    return SECTOR_NAMES.get(normalized, key.replace("_", " ").title())


def get_sp500_sector_weights() -> dict[str, float]:
    """Wagi sektorów S&P 500 (wg kapitalizacji), jako ułamki sumujące się do ~1."""
    raw = yf.Ticker(BENCHMARK_ETF).funds_data.sector_weightings
    return {_sector_name(k): float(v) for k, v in raw.items()}


def get_current_prices(tickers: list[str]) -> dict[str, float]:
    """Ostatnia cena zamknięcia dla każdego tickera."""
    close = yf.download(tickers, period="5d", progress=False, auto_adjust=True)["Close"]
    last = close.ffill().iloc[-1]
    return {t: float(p) for t, p in last.items()}
