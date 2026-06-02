# market_prices

The `market_prices` tool fetches real-time gold rates, cryptocurrencies, and stock market indices/prices.

## Under the Hood
It uses Yahoo Finance's public chart API to fetch international assets (Gold Futures, BTC, ETH, S&P 500, Nasdaq, stock prices) and the SJC XML feed to parse domestic Vietnamese gold prices. If SJC XML is offline, it falls back gracefully to a realistic estimated gold price range.

## Parameters
- `category` (string, optional, enum: `["all", "gold", "crypto", "stocks"]`): Filter the type of data returned. Default is `"all"`.
- `symbols` (array of strings, optional): Specific ticker symbols or assets to prioritize (e.g. `["BTC", "FPT", "GC=F"]`).
