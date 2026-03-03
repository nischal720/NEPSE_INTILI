import requests
import pandas as pd
from datetime import datetime, timedelta
from data.db_connector import db
import logging
import json
import time

logger = logging.getLogger(__name__)

class FloorsheetScraper:
    """Scraper for NEPSE floorsheet data using Chukul API"""
    
    def __init__(self):
        self.base_url = "https://chukul.com/api/data/v2"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://chukul.com/",
            "Origin": "https://chukul.com"
        }
    
    def scrape_floorsheet(self, date=None):
        """Scrape floorsheet data for a specific date using pagination"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        all_floorsheet_data = []
        page = 1
        size = 500 # Maximize size per page
        
        try:
            while True:
                url = f"{self.base_url}/floorsheet/bydate/?date={date}&page={page}&size={size}"
                logger.info(f"Fetching floorsheet page {page} from {url}")
                
                response = requests.get(url, headers=self.headers)
                if response.status_code != 200:
                    logger.error(f"Failed to fetch floorsheet page {page}: {response.status_code}")
                    break
                
                data = response.json()
                records = data.get('data', [])
                last_page = data.get('last_page')
                
                if not records:
                    break
                
                parsed_records = self._parse_floorsheet(records, date)
                all_floorsheet_data.extend(parsed_records)
                
                if page >= (last_page or 1):
                    break
                
                page += 1
                # Small delay to avoid rate limiting
                time.sleep(0.5)
                
            return all_floorsheet_data
        except Exception as e:
            logger.error(f"Error scraping floorsheet: {e}")
            return all_floorsheet_data
    
    def _parse_floorsheet(self, records, date):
        """Parse floorsheet data from Chukul API response"""
        floorsheet_data = []
        
        for item in records:
            try:
                # Chukul fields: transaction, symbol, buyer, seller, quantity, rate, amount
                floorsheet_data.append({
                    'contract_id': item.get('transaction'), # Using transaction ID as contract_id
                    'symbol': item.get('symbol', ''),
                    'buyer_broker': str(item.get('buyer')) if item.get('buyer') is not None else '',
                    'seller_broker': str(item.get('seller')) if item.get('seller') is not None else '',
                    'quantity': int(item.get('quantity', 0)),
                    'rate': float(item.get('rate', 0)),
                    'amount': float(item.get('amount', 0)),
                    'trade_date': date,
                    'trade_time': None # Chukul doesn't return trade_time in the bydate API
                })
            except Exception as e:
                logger.warning(f"Error parsing floorsheet item: {e}")
                continue
        
        return floorsheet_data
    
    def save_to_database(self, floorsheet_data):
        """Save floorsheet data to database"""
        if not floorsheet_data:
            logger.warning("No floorsheet data to save")
            return 0
        
        # Process in larger batches to improve performance
        batch_size = 500
        saved_count = 0
        
        query = """
            INSERT INTO floorsheet 
            (contract_id, symbol, buyer_broker, seller_broker, quantity, rate, amount, trade_date, trade_time)
            VALUES (%(contract_id)s, %(symbol)s, %(buyer_broker)s, %(seller_broker)s, 
                    %(quantity)s, %(rate)s, %(amount)s, %(trade_date)s, %(trade_time)s)
            ON DUPLICATE KEY UPDATE
            symbol = VALUES(symbol), buyer_broker = VALUES(buyer_broker),
            seller_broker = VALUES(seller_broker), quantity = VALUES(quantity),
            rate = VALUES(rate), amount = VALUES(amount)
        """
        
        for i in range(0, len(floorsheet_data), batch_size):
            batch = floorsheet_data[i:i + batch_size]
            try:
                db.execute_many(query, batch)
                saved_count += len(batch)
            except Exception as e:
                logger.error(f"Error saving floorsheet batch: {e}")
        
        logger.info(f"Saved {saved_count} floorsheet records")
        return saved_count
    
    def calculate_intelligence(self, symbol, date=None):
        """Calculate floorsheet intelligence for a symbol"""
        if date is None:
            date = datetime.now().date()
        
        try:
            # Get floorsheet data for the symbol
            query = """
                SELECT buyer_broker, seller_broker, quantity, rate
                FROM floorsheet
                WHERE symbol = %s AND trade_date = %s
            """
            records = db.execute_query(query, (symbol, date))
            
            if not records:
                return None
            
            df = pd.DataFrame(records)
            
            # Calculate metrics
            total_volume = df['quantity'].sum()
            
            # Top buyers and sellers
            top_buyers = df.groupby('buyer_broker')['quantity'].sum().nlargest(5)
            top_sellers = df.groupby('seller_broker')['quantity'].sum().nlargest(5)
            
            # Accumulation score
            accumulation_score = ((top_buyers.sum() - top_sellers.sum()) / total_volume) * 100 if total_volume > 0 else 0
            
            # Broker concentration (top 3)
            top_3_volume = max(
                df.groupby('buyer_broker')['quantity'].sum().nlargest(3).sum(),
                df.groupby('seller_broker')['quantity'].sum().nlargest(3).sum()
            )
            broker_concentration = (top_3_volume / total_volume) * 100 if total_volume > 0 else 0
            
            # Whale Activity (Smart Money)
            # Define whale trade as volume > 5000 or top 5% of trades for this symbol
            whale_threshold = max(5000, df['quantity'].quantile(0.95))
            whale_trades = df[df['quantity'] >= whale_threshold]
            
            whale_buy_vol = whale_trades[whale_trades['buyer_broker'].isin(top_buyers.index)]['quantity'].sum()
            whale_sell_vol = whale_trades[whale_trades['seller_broker'].isin(top_sellers.index)]['quantity'].sum()
            
            whale_buy_ratio = (whale_buy_vol / (whale_buy_vol + whale_sell_vol)) * 100 if (whale_buy_vol + whale_sell_vol) > 0 else 50
            whale_activity_score = (len(whale_trades) / len(df)) * 100 if len(df) > 0 else 0

            # Signal refinement with Whale data
            if broker_concentration > 40 and accumulation_score > 15 and whale_buy_ratio > 60:
                signal = 'STRONG_ACCUMULATION'
            elif broker_concentration > 40 and accumulation_score > 15:
                signal = 'ACCUMULATION'
            elif broker_concentration > 40 and accumulation_score < -15 and whale_buy_ratio < 40:
                signal = 'STRONG_DISTRIBUTION'
            elif broker_concentration > 40 and accumulation_score < -15:
                signal = 'DISTRIBUTION'
            else:
                signal = 'NEUTRAL'
            
            return {
                'symbol': symbol,
                'date': date,
                'accumulation_score': float(accumulation_score),
                'broker_concentration': float(broker_concentration),
                'smart_money_signal': str(signal),
                'whale_activity_score': float(whale_activity_score),
                'whale_buy_ratio': float(whale_buy_ratio),
                'top_buyer_broker': str(top_buyers.index[0]) if not top_buyers.empty else None,
                'top_seller_broker': str(top_sellers.index[0]) if not top_sellers.empty else None,
                'top_buyer_quantity': int(top_buyers.iloc[0]) if not top_buyers.empty else 0,
                'top_seller_quantity': int(top_sellers.iloc[0]) if not top_sellers.empty else 0
            }
        except Exception as e:
            logger.error(f"Error calculating intelligence for {symbol}: {e}")
            return None
    
    def save_intelligence(self, intelligence):
        """Save floorsheet intelligence to database"""
        if not intelligence:
            return False
        
        try:
            query = """
                INSERT INTO floorsheet_intelligence 
                (symbol, date, accumulation_score, broker_concentration, smart_money_signal,
                 whale_activity_score, whale_buy_ratio,
                 top_buyer_broker, top_seller_broker, top_buyer_quantity, top_seller_quantity)
                VALUES (%(symbol)s, %(date)s, %(accumulation_score)s, %(broker_concentration)s,
                        %(smart_money_signal)s, %(whale_activity_score)s, %(whale_buy_ratio)s,
                        %(top_buyer_broker)s, %(top_seller_broker)s,
                        %(top_buyer_quantity)s, %(top_seller_quantity)s)
                ON DUPLICATE KEY UPDATE
                accumulation_score = VALUES(accumulation_score),
                broker_concentration = VALUES(broker_concentration),
                smart_money_signal = VALUES(smart_money_signal),
                whale_activity_score = VALUES(whale_activity_score),
                whale_buy_ratio = VALUES(whale_buy_ratio),
                top_buyer_broker = VALUES(top_buyer_broker),
                top_seller_broker = VALUES(top_seller_broker),
                top_buyer_quantity = VALUES(top_buyer_quantity),
                top_seller_quantity = VALUES(top_seller_quantity)
            """
            db.execute_query(query, intelligence)
            logger.info(f"Saved intelligence for {intelligence['symbol']}")
            return True
        except Exception as e:
            logger.error(f"Error saving intelligence: {e}")
            return False
    
    def is_already_fetched(self, date):
        """Check if floorsheet for specific date is already fetched"""
        try:
            query = "SELECT COUNT(*) as count FROM floorsheet WHERE trade_date = %s LIMIT 1"
            result = db.execute_query(query, (date,))
            return result[0]['count'] > 0
        except Exception as e:
            logger.error(f"Error checking if floorsheet is fetched: {e}")
            return False

    def clear_all_daily_tables(self):
        """Truncate floorsheet, floorsheet_intelligence, and trading_signals tables for a fresh start"""
        try:
            logger.info("Truncating daily analysis tables for a fresh state...")
            # Truncate dependent tables first if possible
            db.execute_query("TRUNCATE TABLE trading_signals")
            db.execute_query("TRUNCATE TABLE floorsheet_intelligence")
            db.execute_query("TRUNCATE TABLE floorsheet")
            return True
        except Exception as e:
            logger.error(f"Error truncating tables: {e}")
            try:
                logger.info("Falling back to DELETE for table clearing...")
                db.execute_query("DELETE FROM trading_signals")
                db.execute_query("DELETE FROM floorsheet_intelligence")
                db.execute_query("DELETE FROM floorsheet")
                return True
            except Exception as e2:
                logger.error(f"Failed to clear tables with DELETE: {e2}")
                return False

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
        # If before 3 PM, get previous trading day
        if hour < 15:
            prev = today - timedelta(days=1)
            while prev.weekday() in [4, 5]: # Skip Fri/Sat
                prev = prev - timedelta(days=1)
            return prev
        
        return today

    def run(self):
        """Run the floorsheet scraper synchronously"""
        logger.info("Starting floorsheet scraper (Chukul API)...")
        
        # 1. Clear tables FIRST to ensure fresh state for today's run
        self.clear_all_daily_tables()
        
        initial_target = self.get_target_date()
        logger.info(f"Market-Aware Target Date: {initial_target}")

        # 2. Try to fetch floorsheet data, starting from initial_target and going back up to 5 days if needed
        max_lookback = 5
        floorsheet_data = []
        target_date = initial_target
        
        for i in range(max_lookback):
            date_str = target_date.strftime("%Y-%m-%d")
            logger.info(f"Attempting to fetch floorsheet for {date_str} (Lookback: {i})")
            
            floorsheet_data = self.scrape_floorsheet(date_str)
            
            if floorsheet_data:
                logger.info(f"Successfully found floorsheet data for {date_str}")
                break
            else:
                logger.info(f"No floorsheet data found for {date_str}. Market might have been closed.")
                target_date = target_date - timedelta(days=1)
        
        if not floorsheet_data:
            logger.error("Could not find floorsheet data in any of the last 5 days.")
            return {
                'floorsheet_records': 0,
                'intelligence_records': 0,
                'status': 'NO_DATA_AFTER_LOOKBACK',
                'timestamp': datetime.now()
            }
            
        saved_count = self.save_to_database(floorsheet_data)
        
        # Calculate intelligence for each symbol (excluding Mutual Funds) using the found target_date
        # Get non-Mutual Fund symbols
        non_mf_query = "SELECT symbol FROM company_info WHERE sector != 'Mutual Fund'"
        valid_symbols = set(row['symbol'] for row in db.execute_query(non_mf_query))
        
        symbols = set(item['symbol'] for item in floorsheet_data if item['symbol'] in valid_symbols)
        intelligence_saved = 0
        
        for symbol in symbols:
            intelligence = self.calculate_intelligence(symbol, target_date)
            if intelligence and self.save_intelligence(intelligence):
                intelligence_saved += 1
        
        logger.info(f"Scraping complete for {target_date}: {saved_count} trades, {intelligence_saved} intelligence records")
        
        return {
            'target_date': target_date,
            'floorsheet_records': saved_count,
            'intelligence_records': intelligence_saved,
            'status': 'SUCCESS',
            'timestamp': datetime.now()
        }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = FloorsheetScraper()
    result = scraper.run()
    print(f"Scraping result: {result}")


