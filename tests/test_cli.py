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

