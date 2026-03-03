import requests
import pandas as pd
from datetime import datetime, timedelta
from data.db_connector import db
import logging
import json

logger = logging.getLogger(__name__)

class NepseScraper:
    """Scraper for NEPSE market data using Chukul API"""
    
    def __init__(self):
        self.base_url = "https://chukul.com/api/data/v2"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://chukul.com/",
            "Origin": "https://chukul.com"
        }
    
    def get_target_date(self):
        """Determine target date based on market hours and weekend"""
        now = datetime.now()
        today = now.date()
        weekday = today.weekday() # Mon=0, ..., Sun=6
        hour = now.hour
        
        # NEPSE Trading: Sun-Thu (11 AM - 3 PM)
        # Weekends/Holidays: Friday (4), Saturday (5)
        
        if weekday in [4, 5]: # Friday or Saturday
            # Go back to Thursday
            lookback = 1 if weekday == 4 else 2
            return today - timedelta(days=lookback)
        
        # It's Sunday to Thursday or Monday
        # If before 11 AM, get previous trading day
        if hour < 11:
            prev = today - timedelta(days=1)
            while prev.weekday() in [4, 5]: # Skip Fri/Sat
                prev = prev - timedelta(days=1)
            return prev
        
        return today

    def scrape_live_market(self, target_date):
        """Scrape live market data from Chukul"""
        url = f"{self.base_url}/live-market/"
        try:
            logger.info(f"Fetching live market data from {url}")
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                parsed = self._parse_market_data(data, target_date)
                if parsed:
                    return parsed
                
            # If empty, try to get last available market summary (fallback)
            logger.info("Live market empty or failed. Attempting fallback to last trading day.")
            # Chukul doesn't have a direct 'last trading day' live-market endpoint easily guessable
            # but we can look at history or just log that we fall back to existing DB data
            return []
        except Exception as e:
            logger.error(f"Error scraping market data: {e}")
            return []
    
    def _parse_market_data(self, data, target_date):
        """Parse market data from Chukul API response"""
        market_data = []
        
        # Chukul returns a list for live-market

        # Chukul returns a list for live-market
        for item in data:
            try:
                # Use current date as Chukul timestamp might be UTC or slightly delayed
                market_data.append({
                    'symbol': item.get('symbol'),
                    'date': target_date,
                    'open': float(item.get('open') or 0),
                    'high': float(item.get('high') or 0),
                    'low': float(item.get('low') or 0),
                    'close': float(item.get('ltp') or 0), # Using LTP as close for live data
                    'ltp': float(item.get('ltp') or 0),
                    'volume': int(item.get('volume') or 0),
                    'change_percent': float(item.get('percentage_change') or 0),
                    'transactions': 0 # Chukul live-market item doesn't seem to have total trades
                })
            except Exception as e:
                logger.warning(f"Error parsing item {item.get('symbol', 'Unknown')}: {e}")
                continue
        
        return market_data
    
    def save_to_database(self, market_data):
        """Save market data to database"""
        if not market_data:
            logger.warning("No market data to save")
            return 0
        
        saved_count = 0
        for data in market_data:
            try:
                query = """
                    INSERT INTO market_data 
                    (symbol, date, open, high, low, close, volume, ltp, change_percent, transactions)
                    VALUES (%(symbol)s, %(date)s, %(open)s, %(high)s, %(low)s, %(close)s, 
                            %(volume)s, %(ltp)s, %(change_percent)s, %(transactions)s)
                    ON DUPLICATE KEY UPDATE
                    open = VALUES(open), high = VALUES(high), low = VALUES(low),
                    close = VALUES(close), volume = VALUES(volume), ltp = VALUES(ltp),
                    change_percent = VALUES(change_percent), transactions = VALUES(transactions)
                """
                db.execute_query(query, data)
                saved_count += 1
            except Exception as e:
                logger.error(f"Error saving {data['symbol']}: {e}")
        
        logger.info(f"Saved {saved_count} market data records")
        return saved_count
    
    def scrape_index_data(self, target_date):
        """Scrape NEPSE index data from Chukul"""
        url = f"{self.base_url}/market-summary/?type=index"
        try:
            logger.info(f"Fetching index data from {url}")
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                # Find NEPSE index
                nepse = next((item for item in data if item.get('symbol') == 'NEPSE'), None)
                if nepse:
                    return [{
                        'index_name': 'NEPSE',
                        'date': target_date,
                        'value': float(nepse.get('close') or 0),
                        'change_percent': float(nepse.get('percentage_change') or 0),
                        'volume': int(nepse.get('volume') or 0)
                    }]
            return []
        except Exception as e:
            logger.error(f"Error scraping index data: {e}")
            return []
    
    def save_index_data(self, index_data):
        """Save index data to database"""
        if not index_data:
            return 0
        
        saved_count = 0
        for data in index_data:
            try:
                query = """
                    INSERT INTO index_data 
                    (index_name, date, value, change_percent, volume)
                    VALUES (%(index_name)s, %(date)s, %(value)s, %(change_percent)s, %(volume)s)
                    ON DUPLICATE KEY UPDATE
                    value = VALUES(value), change_percent = VALUES(change_percent),
                    volume = VALUES(volume)
                """
                db.execute_query(query, data)
                saved_count += 1
            except Exception as e:
                logger.error(f"Error saving index data: {e}")
        
        logger.info(f"Saved {saved_count} index data records")
        return saved_count
    
    def run(self):
        """Run the scraper synchronously"""
        logger.info("Starting NEPSE market data scraper (Chukul API)...")
        
        target_date = self.get_target_date()
        logger.info(f"Market-Aware Target Date: {target_date}")

        # Scrape market data
        market_data = self.scrape_live_market(target_date)
        market_saved = self.save_to_database(market_data)
        
        # Scrape index data
        index_data = self.scrape_index_data(target_date)
        index_saved = self.save_index_data(index_data)
        
        logger.info(f"Scraping complete: {market_saved} stocks, {index_saved} indices")
        
        return {
            'market_records': market_saved,
            'index_records': index_saved,
            'timestamp': datetime.now()
        }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = NepseScraper()
    result = scraper.run()
    print(f"Scraping result: {result}")


