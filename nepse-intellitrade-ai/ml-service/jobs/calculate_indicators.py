import pandas as pd
import numpy as np
from data.db_connector import db
from features.technical_indicators import TechnicalIndicators
import logging

logger = logging.getLogger(__name__)

class TechnicalIndicatorCalculator:
    """Calculate and store technical indicators"""
    
    def calculate_for_symbol(self, symbol: str, days: int = 1000):
        """Calculate technical indicators for a symbol"""
        try:
            # Fetch market data
            query = """
                SELECT symbol, date, open, high, low, close, volume
                FROM market_data
                WHERE symbol = %s
                ORDER BY date ASC
                LIMIT %s
            """
            results = db.execute_query(query, (symbol, days))
            
            if not results or len(results) < 20:
                logger.warning(f"Insufficient data for {symbol}")
                return False
            
            df = pd.DataFrame(results)
            df['date'] = pd.to_datetime(df['date'])
            
            # Calculate indicators
            df_with_indicators = TechnicalIndicators.calculate_all_indicators(df)
            
            # Filter rows where at least some key indicators are calculated
            # EMA 20 is a good baseline.
            df_to_save = df_with_indicators[df_with_indicators['ema_20'].notna()].copy()
            
            if df_to_save.empty:
                logger.warning(f"No valid indicators calculated for {symbol}")
                return False

            # Convert NaN to None for MySQL compatibility (NULL)
            # We convert to object type first to allow None
            df_to_save = df_to_save.where(pd.notna(df_to_save), None)
            
            # Prepare data for execute_many
            save_query = """
                INSERT INTO technical_indicators 
                (symbol, date, ema_20, rsi_14, macd, macd_signal, macd_histogram, 
                 vwap, bb_upper, bb_middle, bb_lower, bb_width, atr_14, 
                 volume_ratio, volume_breakout, roc_12, mfi_14, adx_14)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                ema_20 = VALUES(ema_20), 
                rsi_14 = VALUES(rsi_14), 
                macd = VALUES(macd),
                macd_signal = VALUES(macd_signal), 
                macd_histogram = VALUES(macd_histogram),
                vwap = VALUES(vwap),
                bb_upper = VALUES(bb_upper),
                bb_middle = VALUES(bb_middle),
                bb_lower = VALUES(bb_lower),
                bb_width = VALUES(bb_width),
                atr_14 = VALUES(atr_14),
                volume_ratio = VALUES(volume_ratio),
                volume_breakout = VALUES(volume_breakout),
                roc_12 = VALUES(roc_12),
                mfi_14 = VALUES(mfi_14),
                adx_14 = VALUES(adx_14)
            """
            
            # Helper function to safely convert values, replacing NaN with None
            def safe_value(val):
                if pd.isna(val) or (isinstance(val, float) and np.isnan(val)):
                    return None
                return float(val) if val is not None else None
            
            params_list = []
            for _, row in df_to_save.iterrows():
                # Convert Timestamp to string for MySQL compatibility
                date_str = row['date'].strftime('%Y-%m-%d') if hasattr(row['date'], 'strftime') else str(row['date'])
                
                params_list.append((
                    row['symbol'], 
                    date_str, 
                    safe_value(row['ema_20']), 
                    safe_value(row['rsi_14']),
                    safe_value(row['macd']), 
                    safe_value(row['macd_signal']), 
                    safe_value(row['macd_histogram']),
                    safe_value(row['vwap']),
                    safe_value(row['bb_upper']),
                    safe_value(row['bb_middle']),
                    safe_value(row['bb_lower']),
                    safe_value(row['bb_width']),
                    safe_value(row['atr_14']),
                    safe_value(row['volume_ratio']),
                    safe_value(row['volume_breakout']),
                    safe_value(row['roc_12']),
                    safe_value(row['mfi_14']),
                    safe_value(row['adx_14'])
                ))
            
            if params_list:
                db.execute_many(save_query, params_list)
                logger.info(f"Calculated and saved {len(params_list)} indicator records for {symbol}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error calculating indicators for {symbol}: {e}")
            return False
    
    def calculate_all_symbols(self):
        """Calculate indicators for all symbols in database"""
        try:
            # Get all unique symbols
            query = "SELECT DISTINCT symbol FROM market_data"
            symbols = db.execute_query(query)
            
            success_count = 0
            for row in symbols:
                symbol = row['symbol']
                if self.calculate_for_symbol(symbol):
                    success_count += 1
            
            logger.info(f"Calculated indicators for {success_count}/{len(symbols)} symbols")
            return success_count
            
        except Exception as e:
            logger.error(f"Error calculating indicators for all symbols: {e}")
            return 0

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    calculator = TechnicalIndicatorCalculator()
    result = calculator.calculate_all_symbols()
    print(f"Calculated indicators for {result} symbols")
