
import pandas as pd


def portfolio_sector_weights(holdings: pd.DataFrame, sectors: dict, prices: dict) -> pd.Series:
    """Udział każdego sektora w wartości portfela (ułamki sumujące się do 1).

    Wartość pozycji = quantity * bieżąca cena; gdy ceny brak, użyta jest buy_price.
    """
    df = holdings.copy()
    price = df["ticker"].map(prices).fillna(df["buy_price"])
    df["value"] = df["quantity"] * price
    df["sector"] = df["ticker"].map(sectors).fillna("Unknown")
    by_sector = df.groupby("sector")["value"].sum()
    return by_sector / by_sector.sum()


def comp_stock_sector(ticker: str) -> float:
    current_price = download_price(ticker)
    
    avg_price_buy = sum_price(ticker)

    perform = ((current_price - avg_price_buy)/avg_price_buy) * 100  
    