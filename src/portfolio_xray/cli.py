import argparse
from datetime import date
from portfolio_xray.db import connect, init_db, add_holding, delete_holding, get_holdings
from portfolio_xray.models import Holding
from portfolio_xray import market_data
from portfolio_xray.analysis import portfolio_sector_weights, compare_sectors

def main(argv=None):
    parser = argparse.ArgumentParser(prog="portfolio_xray")

    parser.add_argument("--db", default="portfolio.db")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # subparser add
    add = subparsers.add_parser("add", help="Add a new holding")
    
    add.add_argument("ticker", help="Ticker symbol of the holding")
    add.add_argument("quantity", type=float, help="Quantity of the holding")
    add.add_argument("buy_price", type=float, help="Buy price of the holding")
    add.add_argument("buy_date", nargs="?", help="Buy date of the holding (YYYY-MM-DD)", default=date.today().isoformat())

    # subparser delete
    delete = subparsers.add_parser("delete", help="Delete a holding")
    
    delete.add_argument("id", type=int, help="ID of the holding to delete")

    # subparser list
    list_holdings = subparsers.add_parser("list", help="List all holdings")
    # list_holdings.add_argument("--sort", choices=["ticker", "quantity", "buy_price", "buy_date"], help="Sort by a specific column")
    # TODO: --sort not implemented yet

    # subparser sectors
    subparsers.add_parser("sectors", help="Compare portfolio sector weights with the S&P 500")

    args = parser.parse_args(argv)

    conn = connect(args.db)
    init_db(conn)

    if args.command == "add":
        holding = Holding(ticker=args.ticker, quantity=args.quantity, buy_price=args.buy_price, buy_date=args.buy_date)
        print(f"Holding added: {holding}, id: {add_holding(conn, holding)}")

    
    elif args.command == "delete":
        
        holding = Holding(id=args.id, ticker="", quantity=0, buy_price=0, buy_date="")
        if delete_holding(conn, holding):
        
            print(f"Holding with ID {args.id} deleted.")
        else:
        
            print(f"Holding with ID {args.id} not found.")

    elif args.command == "list":
        holdings_list = get_holdings(conn)
        if holdings_list.empty:
            print("You currently have no stocks in your database")
        else:
            print(holdings_list)

    elif args.command == "sectors":
        holdings = get_holdings(conn)
        if holdings.empty:
            print("You currently have no stocks in your database")
            return
        tickers = holdings["ticker"].unique().tolist()
        sectors = {t: market_data.get_sector(t) for t in tickers}
        prices = market_data.get_current_prices(tickers)
        weights = portfolio_sector_weights(holdings, sectors, prices)
        result = compare_sectors(weights, market_data.get_sp500_sector_weights())
        print("Sector weights in % (portfolio vs S&P 500):")
        print((result * 100).round(1).to_string())


if __name__ == "__main__":
    main()