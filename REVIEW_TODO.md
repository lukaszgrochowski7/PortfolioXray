# Review: sektory i industry (gałąź `feat/comp_stock-sector`)

Stan na 2026-12-07. Kod pisany z Claude, jeszcze nieprzeczytany.
Nie commitować tej notatki, usunąć po review.

## 1. Przeczytać kod

### [src/portfolio_xray/market_data.py](src/portfolio_xray/market_data.py): wszystko z internetu (yfinance)
- [ ] `get_industry` ([l. 25](src/portfolio_xray/market_data.py#L25)): zwraca `(sector, industry)` z `.info`
- [ ] `get_sector` ([l. 33](src/portfolio_xray/market_data.py#L33)): sam sektor
- [ ] `get_current_prices` ([l. 44](src/portfolio_xray/market_data.py#L44)): ostatnia cena zamknięcia. Po co: wagi sektorów liczymy po dzisiejszej wartości, nie po `buy_price`
- [ ] `_yahoo_key` ([l. 51](src/portfolio_xray/market_data.py#L51)): nazwa → klucz Yahoo, np. "Oil & Gas Integrated" → `oil-gas-integrated`
- [ ] `_index_return` ([l. 66](src/portfolio_xray/market_data.py#L66)): zwrot indeksu od daty: `(koniec / start - 1) * 100`
- [ ] `sector_performance_since_buy` ([l. 80](src/portfolio_xray/market_data.py#L80)): zwrot sektora **i** industry od najwcześniejszego zakupu (indeksy Yahoo, np. Semiconductors = `^YH31130020`)
- [ ] `SECTOR_NAMES` + `_sector_name` ([l. 37](src/portfolio_xray/market_data.py#L37)): używane tylko przez usuniętą `get_sp500_sector_weights`; zostawić albo wyrzucić

### [src/portfolio_xray/analysis.py](src/portfolio_xray/analysis.py): liczenie bez internetu
- [ ] `portfolio_sector_weights` ([l. 5](src/portfolio_xray/analysis.py#L5)): udział sektorów w portfelu
- [ ] `comp_stock_sector` ([l. 18](src/portfolio_xray/analysis.py#L18)): Twoja, niedokończona (`download_price` nie istnieje)

### [src/portfolio_xray/cli.py](src/portfolio_xray/cli.py): komenda `sectors`
- [ ] [l. 6](src/portfolio_xray/cli.py#L6) i [l. 62–73](src/portfolio_xray/cli.py#L62-L73): **zepsute**, używa usuniętych `compare_sectors` i `get_sp500_sector_weights`. Decyzja: przywrócić je albo przerobić komendę

## 2. Testy

Uruchamianie: `py -m pytest -q` (z głównego folderu projektu)

**Teraz: pełne testy się NIE uruchamiają** (`ImportError: cannot import name 'compare_sectors'`).
Pojedynczo działają: `py -m pytest -q tests/test_market_data.py tests/test_db.py`

- [ ] [tests/test_market_data.py](tests/test_market_data.py): 5 testów, OK
  - `FakeIndex` podmienia Yahoo, więc testy działają bez internetu
  - `test_sector_and_industry_returns`: sektor +10%, industry +25%
  - `test_yahoo_key`: 4 przykłady zamiany nazw
- [ ] [tests/test_analysis.py](tests/test_analysis.py): **nie działa**
  - `test_weights_*`: OK po naprawie importu
  - `test_compare_sectors_includes_missing_sectors`: do usunięcia albo do przywrócenia razem z `compare_sectors`
- [ ] [tests/test_cli.py](tests/test_cli.py): **nie działa** (import przez `cli.py`)
  - `test_sectors` ([l. 27](tests/test_cli.py#L27)): do poprawy razem z komendą `sectors`
- [ ] [tests/test_db.py](tests/test_db.py): bez zmian, OK
- [ ] Po naprawie: `py -m pytest -q` ma pokazać wszystko na zielono

## 3. Teoria: indeksy sektorów i industry w Yahoo

- Yahoo liczy własny indeks dla każdego sektora i industry, symbole zaczynają się od `^YH`:
  ```
  ^YH311        Technology (sektor)
  ^YH31130020   └─ Semiconductors (industry)
     ─┬─ ──┬───
      │    └ kod industry w sektorze
      └ kod sektora (311 = Technology, 309 = Energy)
  ```
- **Nie da się ich kupić.** To nie ETF ani akcja, tylko indeks do porównań.
- **Liczy się tylko zmiana.** Sama wartość (np. ~7 500 000) nic nie znaczy, dlatego liczymy `koniec / start - 1`.
- **Ważone kapitalizacją.** W Semiconductors NVIDIA to ~37%, Broadcom ~18%, więc zwrot industry to w dużej mierze zwrot NVIDII.
- Benchmarki, które da się kupić: ETF-y sektorowe (XLK, XLE…), a dla niektórych industry ETF-y branżowe (np. SMH, SOXX dla półprzewodników).
- Sprawdzenie w Pythonie:
  ```python
  yf.Sector("technology").industries                # wszystkie industry: key, name, symbol, waga
  yf.Industry("semiconductors").symbol              # ^YH31130020
  yf.Industry("semiconductors").top_companies       # największe spółki i ich wagi
  yf.Ticker("NVDA").info["industryKey"]             # klucz industry dla spółki
  ```

**Do poczytania:**
- [yfinance: Sector and Industry (oficjalna dokumentacja)](https://ranaroussi.github.io/yfinance/reference/yfinance.sector_industry.html)
- [yfinance.Sector (API)](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Sector.html)
- [yfinance.Industry (API)](https://ranaroussi.github.io/yfinance/reference/api/yfinance.Industry.html)
- [Yahoo Finance: sektor Technology](https://finance.yahoo.com/sectors/technology/): tabela industry z wagami i zwrotami, po kliknięciu w industry jego strona

## 4. Do zrobienia potem

- [ ] Napisać `sector_rindustry` ([l. 56](src/portfolio_xray/market_data.py#L56)), może po prostu wywołać `get_industry`
- [ ] Napisać `earliest_buy_date` ([l. 61](src/portfolio_xray/market_data.py#L61)), pewnie w `db.py`, bo czyta z bazy (wtedy dopasować wywołanie w `sector_performance_since_buy`)
- [ ] Zapis wyniku `sector_performance_since_buy` do bazy (nowa tabela w `db.py`)
- [ ] Usunąć stary `src/stocks.py`
- [ ] `requirements.txt`: dopisany `yfinance==1.8.0`
