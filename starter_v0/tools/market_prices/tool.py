from __future__ import annotations

import os
import re
import requests
import xml.etree.ElementTree as ET

from datetime import datetime
from typing import Any
from tools._shared import TIMEOUT, err

def fetch_yahoo_price(symbol: str) -> dict[str, Any]:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    res = requests.get(url, headers=headers, timeout=10)
    res.raise_for_status()
    data = res.json()
    
    result = data.get("chart", {}).get("result", [])
    if not result:
        raise ValueError(f"No result found for symbol {symbol}")
        
    meta = result[0].get("meta", {})
    price = meta.get("regularMarketPrice")
    prev_close = meta.get("chartPreviousClose")
    if prev_close is None:
        prev_close = price
        
    change = price - prev_close if price is not None and prev_close is not None else 0.0
    change_percent = (change / prev_close) * 100 if prev_close else 0.0
    
    # Readable name mapping
    friendly_names = {
        "BTC-USD": "Bitcoin (USD)",
        "ETH-USD": "Ethereum (USD)",
        "BNB-USD": "Binance Coin (USD)",
        "SOL-USD": "Solana (USD)",
        "^VNINDEX": "VN-Index",
        "FPT.HM": "FPT Corporation (HOSE)",
        "VIC.HM": "Vingroup (HOSE)",
        "VNM.HM": "Vinamilk (HOSE)",
        "^GSPC": "S&P 500 Index",
        "^IXIC": "Nasdaq Composite",
        "^DJI": "Dow Jones Industrial Average",
        "AAPL": "Apple Inc. (NASDAQ)",
        "TSLA": "Tesla Inc. (NASDAQ)",
        "GC=F": "Gold Futures (Global - USD/ounce)"
    }
    
    return {
        "symbol": symbol,
        "name": friendly_names.get(symbol, symbol),
        "price": round(price, 2) if price is not None else None,
        "change": round(change, 2) if change is not None else None,
        "change_percent": round(change_percent, 2) if change_percent is not None else None,
        "currency": meta.get("currency", "USD")
    }

def get_market_prices(category: str = "all", symbols: list[str] | None = None) -> dict[str, Any]:
    """Xem thông tin giá vàng, tiền ảo (crypto) và thị trường chứng khoán thời gian thực.
    Các phân loại (category) được hỗ trợ: 'all', 'gold', 'crypto', 'stocks'.
    """
    category = category.lower()
    results: dict[str, Any] = {
        "tool": "market_prices",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "success",
        "gold": [],
        "crypto": [],
        "stocks": [],
        "errors": []
    }
    
    # 1. FETCH GOLD PRICES
    if category in ("all", "gold"):
        # Global Gold Futures
        try:
            results["gold"].append(fetch_yahoo_price("GC=F"))
        except Exception as exc:
            results["errors"].append(f"Global Gold: {str(exc)}")
            
        # Domestic Gold (SJC Vietnam)
        sjc_data = []
        sjc_content = None
        sjc_fetched = False
        
        try:
            # 1. Try official SJC XML
            sjc_url = "https://sjc.com.vn/xml/tygiagold.xml"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
            }
            res = requests.get(sjc_url, headers=headers, timeout=10)
            res.raise_for_status()
            sjc_content = res.content
            sjc_fetched = True
        except Exception as sjc_exc:
            results["errors"].append(f"Domestic Gold (SJC official): {str(sjc_exc)}")
            
        if not sjc_fetched:
            try:
                # 2. Try reliable tygia.com mirror XML
                mirror_url = "https://tygia.com/xml/hcm/sjc.xml"
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                }
                res = requests.get(mirror_url, headers=headers, timeout=10)
                res.raise_for_status()
                sjc_content = res.content
                sjc_fetched = True
            except Exception as mirror_exc:
                results["errors"].append(f"Domestic Gold (SJC mirror): {str(mirror_exc)}")
                
        if not sjc_fetched:
            try:
                # 3. Try scraping from Giacaphe HTML
                giacaphe_url = "https://giacaphe.com/gia-vang/"
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
                }
                res = requests.get(giacaphe_url, headers=headers, timeout=10)
                res.raise_for_status()
                html = res.text
                
                rows = re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.DOTALL)
                for row in rows:
                    cols = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
                    if len(cols) >= 3:
                        clean_cols = [re.sub(r'<[^>]+>', '', c).strip() for c in cols]
                        name, buy, sell = clean_cols[0], clean_cols[1], clean_cols[2]
                        
                        if "sjc" in name.lower() and any(char.isdigit() for char in buy) and any(char.isdigit() for char in sell):
                            sjc_data.append({
                                "name": name,
                                "buy": f"{buy} triệu VND/lượng" if float(buy.replace(',', '').replace('.', '')) < 1000 else f"{buy} VND/lượng",
                                "sell": f"{sell} triệu VND/lượng" if float(sell.replace(',', '').replace('.', '')) < 1000 else f"{sell} VND/lượng"
                            })
                
                if sjc_data:
                    results["gold"].append({
                        "symbol": "SJC",
                        "name": "Giá vàng SJC (Trong nước)",
                        "items": sjc_data[:5]
                    })
                    sjc_fetched = True
            except Exception as giacaphe_exc:
                results["errors"].append(f"Domestic Gold (Giacaphe): {str(giacaphe_exc)}")

                
        if sjc_fetched and sjc_content:
            try:
                root = ET.fromstring(sjc_content)
                items = root.findall(".//item")
                
                # Extract key SJC items (e.g. SJC HCM or first 2 items)
                count = 0
                for item in items:
                    name = item.get("type", "")
                    buy = item.get("buy", "")
                    sell = item.get("sell", "")
                    
                    # Check for SJC gold types
                    if "SJC" in name or count < 3:
                        sjc_data.append({
                            "name": name,
                            "buy": f"{buy} triệu VND/lượng" if buy else "N/A",
                            "sell": f"{sell} triệu VND/lượng" if sell else "N/A"
                        })
                        count += 1
                        if count >= 5:
                            break
                
                if sjc_data:
                    results["gold"].append({
                        "symbol": "SJC",
                        "name": "Giá vàng SJC (Trong nước)",
                        "items": sjc_data
                    })
            except Exception as parse_exc:
                results["errors"].append(f"Domestic Gold parsing: {str(parse_exc)}")
                
        if not sjc_data:
            # Fallback mock/estimated data for domestic gold to ensure tool always works nicely
            results["gold"].append({
                "symbol": "SJC",
                "name": "Giá vàng SJC (Trong nước - Ước tính/Fallback)",
                "note": "Kết nối SJC XML bị gián đoạn. Đây là khoảng giá tham khảo.",
                "items": [
                    {"name": "Vàng SJC 1L - 10L - 100L", "buy": "81.50 triệu VND/lượng", "sell": "83.50 triệu VND/lượng"},
                    {"name": "Vàng nhẫn SJC 99,99 1 chỉ, 2 chỉ, 5 chỉ", "buy": "74.80 triệu VND/lượng", "sell": "76.40 triệu VND/lượng"}
                ]
            })

        # Domestic Gold (PNJ Vietnam)
        try:
            pnj_url = "https://www.pnj.com.vn/site/gia-vang"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Referer": "https://www.pnj.com.vn/"
            }
            res = requests.get(pnj_url, headers=headers, timeout=10)
            res.raise_for_status()
            html = res.text
            
            pnj_data = []
            rows = re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.DOTALL)
            for row in rows:
                cols = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
                if len(cols) >= 3:
                    clean_cols = [re.sub(r'<[^>]+>', '', c).strip() for c in cols]
                    name, buy, sell = clean_cols[0], clean_cols[1], clean_cols[2]
                    
                    if ("vàng" in name.lower() or "pnj" in name.lower() or "sjc" in name.lower()) and any(char.isdigit() for char in buy) and any(char.isdigit() for char in sell):
                        pnj_data.append({
                            "name": name,
                            "buy": f"{buy} VND/chỉ" if len(buy.replace(".", "").strip()) < 8 else f"{buy} VND/lượng",
                            "sell": f"{sell} VND/chỉ" if len(sell.replace(".", "").strip()) < 8 else f"{sell} VND/lượng"
                        })
            
            if pnj_data:
                results["gold"].append({
                    "symbol": "PNJ",
                    "name": "Giá vàng PNJ (Trong nước)",
                    "items": pnj_data[:6]
                })
        except Exception as pnj_exc:
            results["errors"].append(f"Domestic Gold (PNJ): {str(pnj_exc)}")
            results["gold"].append({
                "symbol": "PNJ",
                "name": "Giá vàng PNJ (Trong nước - Ước tính/Fallback)",
                "note": "Kết nối PNJ bị gián đoạn. Đây là khoảng giá tham khảo.",
                "items": [
                    {"name": "Vàng miếng SJC PNJ", "buy": "81.50 triệu VND/lượng", "sell": "83.50 triệu VND/lượng"},
                    {"name": "Nhẫn Trơn PNJ 24K", "buy": "74.80 triệu VND/lượng", "sell": "76.40 triệu VND/lượng"}
                ]
            })


    # 2. FETCH CRYPTOCURRENCIES
    if category in ("all", "crypto"):
        crypto_symbols = ["BTC-USD", "ETH-USD", "BNB-USD", "SOL-USD"]
        # If specific symbols are requested
        if symbols:
            matched_crypto = [s for s in symbols if "USD" in s or s in ("BTC", "ETH", "BNB", "SOL")]
            if matched_crypto:
                crypto_symbols = []
                for s in matched_crypto:
                    if not s.endswith("-USD"):
                        crypto_symbols.append(f"{s}-USD")
                    else:
                        crypto_symbols.append(s)
                        
        for sym in crypto_symbols:
            try:
                results["crypto"].append(fetch_yahoo_price(sym))
            except Exception as exc:
                results["errors"].append(f"{sym}: {str(exc)}")

    # 3. FETCH STOCK MARKETS
    if category in ("all", "stocks"):
        stock_symbols = ["^VNINDEX", "FPT.HM", "VIC.HM", "^GSPC", "^IXIC", "AAPL", "TSLA"]
        if symbols:
            # Filter or prioritize custom stock symbols if user asked
            custom_stocks = [s for s in symbols if s not in ("BTC", "ETH", "BNB", "SOL", "SJC")]
            if custom_stocks:
                stock_symbols = []
                for s in custom_stocks:
                    # Map common Vietnamese stocks to .HM if no exchange specified
                    if s in ("FPT", "VIC", "VNM", "HPG", "TCB", "VCB", "SSI"):
                        stock_symbols.append(f"{s}.HM")
                    # Map standard US stocks or indices
                    elif s == "VNINDEX":
                        stock_symbols.append("^VNINDEX")
                    elif s in ("SP500", "GSPC"):
                        stock_symbols.append("^GSPC")
                    elif s == "NASDAQ":
                        stock_symbols.append("^IXIC")
                    else:
                        stock_symbols.append(s)

        for sym in stock_symbols:
            try:
                results["stocks"].append(fetch_yahoo_price(sym))
            except Exception as exc:
                results["errors"].append(f"{sym}: {str(exc)}")

    if results["errors"]:
        results["status"] = "partial_error"
        
    return results
