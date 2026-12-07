import yfinance as yf


def get_industry(ticker: str) -> tuple[str, str]:
    """Zwraca (industry, sector) dla podanego tickera."""
    info = yf.Ticker(ticker).info
    industry = info.get("industry") or "Brak danych"
    sector = info.get("sector") or "Brak danych"
    return sector, industry


print(get_industry("AAPL"))
