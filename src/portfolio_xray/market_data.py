"""Pobieranie danych rynkowych z yfinance. Tylko ten moduł łączy się z internetem."""

import re
from db import first_buy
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




def get_current_prices(tickers: list[str]) -> dict[str, float]:
    """Ostatnia cena zamknięcia dla każdego tickera."""
    close = yf.download(tickers, period="5d", progress=False, auto_adjust=True)["Close"]
    last = close.ffill().iloc[-1]
    return {t: float(p) for t, p in last.items()}


def _yahoo_key(name: str) -> str:
    """Nazwa z .info -> klucz Yahoo, np. 'Software - Application' -> 'software-application'."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")



def earliest_buy_date(ticker: str) -> str:
    return first_buy(ticker)


def _index_return(index: yf.Sector | yf.Industry, start_date: str) -> dict:
    """Zwrot indeksu Yahoo (sektora albo industry) od start_date do ostatniej sesji."""
    close = index.ticker.history(start=start_date)["Close"].dropna()
    if close.empty:
        raise ValueError(f"Brak notowań {index.symbol} od {start_date}")
    start_price = float(close.iloc[0])
    end_price = float(close.iloc[-1])
    return {
        "symbol": index.symbol,
        "end_date": close.index[-1].date().isoformat(),
        "return_pct": (end_price / start_price - 1) * 100,
    }


def sector_performance_since_buy(ticker: str) -> dict:
    """Wynik sektora I industry tickera od jego najwcześniejszej daty zakupu.

    Używa indeksów Yahoo, które obejmują cały rynek USA, np.:
      Technology     -> ^YH311
      Semiconductors -> ^YH31130020
    Zwraca słownik gotowy do zapisania później jako wiersz w bazie.
    """
    sector, industry = sector_industry(ticker)
    start_date = earliest_buy_date(ticker)

    sector_res = _index_return(yf.Sector(_yahoo_key(sector)), start_date)
    industry_res = _index_return(yf.Industry(_yahoo_key(industry)), start_date)

    return {
        "ticker": ticker,
        "sector": sector,
        "industry": industry,
        "start_date": start_date,
        "end_date": industry_res["end_date"],
        "sector_symbol": sector_res["symbol"],
        "sector_return_pct": sector_res["return_pct"],
        "industry_symbol": industry_res["symbol"],
        "industry_return_pct": industry_res["return_pct"],
    }
