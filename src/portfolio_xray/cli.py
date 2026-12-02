import argparse
from datetime import date
from portfolio_xray.db import connect, init_db, add_holding, delete_holding, get_holdings
from portfolio_xray.models import Holding

def main():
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

    args = parser.parse_args()

    conn = connect(args.db)
    init_db(conn)

    if args.command == "add":
        holding = Holding(ticker=args.ticker, quantity=args.quantity, buy_price=args.buy_price, buy_date=args.buy_date)
        add_holding(conn, holding)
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


if __name__ == "__main__":
    main()