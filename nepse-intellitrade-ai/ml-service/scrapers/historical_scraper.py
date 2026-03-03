import requests
import pandas as pd
from datetime import datetime, timedelta
import time
from data.db_connector import db
from utils.config import settings
import logging

logger = logging.getLogger(__name__)

class HistoricalScraper:
    """Scraper for historical NEPSE data from Chukul API"""
    
    def __init__(self):
        self.base_url = "https://chukul.com/api/data/adjhistorydata/data/"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://chukul.com/",
            "Origin": "https://chukul.com"
        }
        
    def get_last_date(self, symbol: str):
        """Get the last recorded date for a symbol from the database"""
        try:
            query = "SELECT MAX(date) as last_date FROM market_data WHERE symbol = %s"
            result = db.execute_query(query, (symbol,))
            if result and result[0]['last_date']:
                return result[0]['last_date']
            return None
        except Exception as e:
            logger.error(f"Error getting last date for {symbol}: {e}")
            return None

    def fetch_historical_data(self, symbol: str, from_timestamp: int = None, to_timestamp: int = None):
        """Fetch historical data for a symbol within a timestamp range"""
        # Default to last 2 years if no range provided
        if to_timestamp is None:
            to_timestamp = int(time.time())
        if from_timestamp is None:
            from_timestamp = to_timestamp - (2 * 365 * 24 * 60 * 60)
        
        url = f"{self.base_url}?symbol={symbol}&from={from_timestamp}&to={to_timestamp}"
        
        try:
            logger.info(f"Fetching historical data for {symbol} from {url}")
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                data = response.json()
                if not data or 't' not in data:
                    logger.warning(f"No data returned for {symbol}")
                    return []
                
                # Parse data
                records = []
                for i in range(len(data['t'])):
                    try:
                        # Convert unix timestamp to date
                        dt = datetime.fromtimestamp(data['t'][i]).date()
                        records.append({
                            'symbol': symbol,
                            'date': dt,
                            'open': float(data['o'][i]),
                            'high': float(data['h'][i]),
                            'low': float(data['l'][i]),
                            'close': float(data['c'][i]),
                            'volume': int(data['vol'][i]),
                            'ltp': float(data['c'][i]),
                            'change_percent': 0, # Not provided in this endpoint
                            'transactions': 0 # Not provided in this endpoint
                        })
                    except Exception as e:
                        continue
                return records
            else:
                logger.error(f"Failed to fetch data for {symbol}: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return []
            
    def save_to_database(self, records: list):
        """Save historical records to database in batches"""
        if not records:
            return 0
            
        query = """
            INSERT INTO market_data 
            (symbol, date, open, high, low, close, ltp, volume, change_percent, transactions)
            VALUES (%(symbol)s, %(date)s, %(open)s, %(high)s, %(low)s, %(close)s, %(ltp)s, %(volume)s, %(change_percent)s, %(transactions)s)
            ON DUPLICATE KEY UPDATE
            open = VALUES(open), high = VALUES(high), low = VALUES(low), 
            close = VALUES(close), ltp = VALUES(ltp), volume = VALUES(volume)
        """
        
        batch_size = 1000
        saved_count = 0
        
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            try:
                db.execute_many(query, batch)
                saved_count += len(batch)
            except Exception as e:
                logger.error(f"Error saving historical batch: {e}")
                
        return saved_count
        
    def prune_old_data(self):
        """Delete records older than settings.DATA_RETENTION_DAYS"""
        try:
            retention_date = (datetime.now() - timedelta(days=settings.DATA_RETENTION_DAYS)).strftime("%Y-%m-%d")
            logger.info(f"Pruning market data older than {retention_date} ({settings.DATA_RETENTION_DAYS} days)")
            
            query = "DELETE FROM market_data WHERE date < %s"
            db.execute_query(query, (retention_date,))
            
            # Also prune indicators to keep DB clean
            query_ind = "DELETE FROM technical_indicators WHERE date < %s"
            db.execute_query(query_ind, (retention_date,))
            
            logger.info("Database pruning complete.")
            return True
        except Exception as e:
            logger.error(f"Error pruning data: {e}")
            return False
        
    def run_for_all_symbols(self):
        """Run historical scraper for all symbols, fetching only missing days"""
        try:
            # First maintenance: Prune old data to keep DB size manageable
            self.prune_old_data()
            
            query = "SELECT symbol FROM company_info WHERE sector NOT IN ('Mutual Fund', 'Promoter')"
            symbols = [row['symbol'] for row in db.execute_query(query)]
            
            if not symbols:
                logger.warning("No symbols found in company_info table.")
                return 0
                
            logger.info(f"Checking historical data for {len(symbols)} symbols.")
            
            total_saved = 0
            today = datetime.now().date()
            weekday = today.weekday()
            
            # Trading Day Logic: NEPSE is closed on Friday (4) and Saturday (5)
            # If today is weekend, target is Thursday
            if weekday == 4: # Friday
                target_end = today - timedelta(days=1)
            elif weekday == 5: # Saturday
                target_end = today - timedelta(days=2)
            else:
                target_end = today
            
            for symbol in symbols:
                last_date = self.get_last_date(symbol)
                
                if last_date:
                    if last_date >= target_end:
                        # Skip if already up to date
                        continue
                    
                    # Incremental sync: only fetch missing days
                    # From start of day AFTER last_date
                    start_time = int(time.mktime(last_date.timetuple())) + 86400 
                    # To end of target_end day
                    end_time = int(time.mktime(target_end.timetuple())) + 86399
                    
                    is_today_only = (last_date == target_end - timedelta(days=1))
                    if is_today_only:
                        logger.info(f"Syncing today's data for {symbol}")
                    else:
                        logger.info(f"Syncing missing data for {symbol}: {last_date} to {target_end}")
                        
                    records = self.fetch_historical_data(symbol, from_timestamp=start_time, to_timestamp=end_time)
                else:
                    # Initial sync: sliding window from config
                    start_time = int(time.time()) - (settings.DATA_RETENTION_DAYS * 24 * 60 * 60)
                    logger.info(f"Initial sync for {symbol} (Last {settings.DATA_RETENTION_DAYS} days)")
                    records = self.fetch_historical_data(symbol, from_timestamp=start_time)

                if records:
                    saved = self.save_to_database(records)
                    total_saved += saved
                
                time.sleep(0.05) # Throttle to prevent API lockout
            
            logger.info(f"Historical Sync complete. Total new records: {total_saved}")
            return total_saved
        except Exception as e:
            logger.error(f"Fatal error in historical scraper: {e}")
            return 0

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = HistoricalScraper()
    scraper.run_for_all_symbols()
