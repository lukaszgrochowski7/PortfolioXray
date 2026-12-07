import pytest
from portfolio_xray.cli import main



def test_list_empty(tmp_path, capsys):
    db = str(tmp_path / "test.db")
    main(["--db", db, "list"])
    out = capsys.readouterr().out
    assert "no stocks" in out

def test_add(tmp_path, capsys):
    db = str(tmp_path / "test.db")
    main(["--db", db, "add", "AAPL", "20", "150", "2026-12-12" ])
    out = capsys.readouterr().out
    assert "Holding added" in out



def test_sectors_empty(tmp_path, capsys):
    db = str(tmp_path / "test.db")
    main(["--db", db, "sectors"])
    out = capsys.readouterr().out
    assert "no stocks" in out


def test_sectors(tmp_path, capsys, monkeypatch):
    from portfolio_xray import market_data

    # podmieniamy funkcje sieciowe, żeby test działał bez internetu
    monkeypatch.setattr(market_data, "get_sector", lambda t: "Technology")
    monkeypatch.setattr(market_data, "get_current_prices", lambda ts: {"AAPL": 200})
    monkeypatch.setattr(market_data, "get_sp500_sector_weights",
                        lambda: {"Technology": 0.3, "Energy": 0.05})

    db = str(tmp_path / "test.db")
    main(["--db", db, "add", "AAPL", "10", "150", "2026-01-01"])
    capsys.readouterr()
    main(["--db", db, "sectors"])
    out = capsys.readouterr().out
    assert "Technology" in out
    assert "70.0" in out   # 100% - 30%
    assert "-5.0" in out   # Energy: 0% - 5%
