"""
Circuit Breaker Analyzer
Tracks stocks hitting or approaching NEPSE's ±10% daily limits
"""
import pandas as pd
import numpy as np
from data.db_connector import db
import logging
from datetime import datetime, date

logger = logging.getLogger(__name__)

class CircuitBreakerAnalyzer:
    """Analyze and track circuit breaker events"""
    
    UPPER_LIMIT = 10.0  # +10%
    LOWER_LIMIT = -10.0  # -10%
    NEAR_THRESHOLD = 9.0  # Alert when within 1% of limit
    
    def __init__(self):
        pass
    
    def check_circuit_breakers(self, trade_date: date = None) -> dict:
        """
        Check all stocks for circuit breaker conditions
        
        Returns:
            dict with 'upper_circuit', 'lower_circuit', 'near_upper', 'near_lower'
        """
        if not trade_date:
            trade_date = date.today()
        
        query = """
            SELECT 
                m.symbol,
                m.ltp as current_price,
                m.change_percent,
                m.volume,
                c.company_name,
                c.sector
            FROM market_data m
            JOIN company_info c ON m.symbol = c.symbol
            WHERE m.date = %s
            ORDER BY ABS(m.change_percent) DESC
        """
        
        results = db.execute_query(query, (trade_date,))
        
        if not results:
            logger.warning(f"No market data found for {trade_date}")
            return {
                'upper_circuit': [],
                'lower_circuit': [],
                'near_upper': [],
                'near_lower': [],
                'count': 0
            }
        
        upper_circuit = []
        lower_circuit = []
        near_upper = []
        near_lower = []
        
        for row in results:
            change_pct = float(row['change_percent'])
            current_price = float(row['current_price'])
            prev_close = current_price / (1 + change_pct / 100) if (1 + change_pct / 100) != 0 else current_price
            
            # Upper circuit (+10%)
            if change_pct >= self.UPPER_LIMIT:
                upper_circuit.append({
                    'symbol': row['symbol'],
                    'company': row['company_name'],
                    'sector': row['sector'],
                    'price': current_price,
                    'previous_close': prev_close,
                    'change_percent': change_pct,
                    'volume': int(row['volume'])
                })
                
                # Save to database
                self._save_circuit_alert(
                    row['symbol'], 
                    trade_date, 
                    'UPPER_CIRCUIT',
                    current_price,
                    prev_close,
                    change_pct,
                    int(row['volume'])
                )
            
            # Lower circuit (-10%)
            elif change_pct <= self.LOWER_LIMIT:
                lower_circuit.append({
                    'symbol': row['symbol'],
                    'company': row['company_name'],
                    'sector': row['sector'],
                    'price': current_price,
                    'previous_close': prev_close,
                    'change_percent': change_pct,
                    'volume': int(row['volume'])
                })
                
                self._save_circuit_alert(
                    row['symbol'],
                    trade_date,
                    'LOWER_CIRCUIT',
                    current_price,
                    prev_close,
                    change_pct,
                    int(row['volume'])
                )
            
            # Near upper (+9% to +9.99%)
            elif change_pct >= self.NEAR_THRESHOLD and change_pct < self.UPPER_LIMIT:
                near_upper.append({
                    'symbol': row['symbol'],
                    'company': row['company_name'],
                    'price': current_price,
                    'change_percent': change_pct,
                    'volume': int(row['volume'])
                })
                
                self._save_circuit_alert(
                    row['symbol'],
                    trade_date,
                    'NEAR_UPPER',
                    current_price,
                    prev_close,
                    change_pct,
                    int(row['volume'])
                )
            
            # Near lower (-9% to -9.99%)
            elif change_pct <= -self.NEAR_THRESHOLD and change_pct > self.LOWER_LIMIT:
                near_lower.append({
                    'symbol': row['symbol'],
                    'company': row['company_name'],
                    'price': current_price,
                    'change_percent': change_pct,
                    'volume': int(row['volume'])
                })
                
                self._save_circuit_alert(
                    row['symbol'],
                    trade_date,
                    'NEAR_LOWER',
                    current_price,
                    prev_close,
                    change_pct,
                    int(row['volume'])
                )
        
        total_alerts = len(upper_circuit) + len(lower_circuit) + len(near_upper) + len(near_lower)
        
        logger.info(f"Circuit check for {trade_date}: {len(upper_circuit)} upper, {len(lower_circuit)} lower, "
                   f"{len(near_upper)} near upper, {len(near_lower)} near lower")
        
        return {
            'date': str(trade_date),
            'upper_circuit': upper_circuit,
            'lower_circuit': lower_circuit,
            'near_upper': near_upper,
            'near_lower': near_lower,
            'count': total_alerts
        }
    
    def _save_circuit_alert(self, symbol: str, alert_date: date, limit_type: str,
                           price: float, previous_close: float, change_percent: float,
                           volume: int):
        """Save circuit alert to database"""
        try:
            change_amount = price - previous_close
            
            query = """
                INSERT INTO circuit_alerts 
                (symbol, alert_date, alert_time, price, previous_close, change_amount, 
                 change_percent, limit_type, volume)
                VALUES (%s, %s, NOW(), %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                price = VALUES(price),
                change_amount = VALUES(change_amount),
                change_percent = VALUES(change_percent),
                volume = VALUES(volume)
            """
            
            db.execute_query(query, (
                symbol, alert_date, price, previous_close, change_amount,
                change_percent, limit_type, volume
            ))
        except Exception as e:
            logger.error(f"Error saving circuit alert for {symbol}: {e}")
    
    def get_circuit_history(self, symbol: str, days: int = 30) -> list:
        """Get circuit breaker history for a symbol"""
        query = """
            SELECT * FROM circuit_alerts
            WHERE symbol = %s
            AND alert_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
            ORDER BY alert_date DESC, alert_time DESC
        """
        
        return db.execute_query(query, (symbol, days))
    
    def get_frequent_circuit_stocks(self, days: int = 30, min_count: int = 3) -> list:
        """Find stocks that frequently hit circuits"""
        query = """
            SELECT 
                symbol,
                COUNT(*) as circuit_count,
                SUM(CASE WHEN limit_type IN ('UPPER_CIRCUIT', 'NEAR_UPPER') THEN 1 ELSE 0 END) as upper_count,
                SUM(CASE WHEN limit_type IN ('LOWER_CIRCUIT', 'NEAR_LOWER') THEN 1 ELSE 0 END) as lower_count,
                AVG(ABS(change_percent)) as avg_move_percent
            FROM circuit_alerts
            WHERE alert_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
            GROUP BY symbol
            HAVING COUNT(*) >= %s
            ORDER BY circuit_count DESC
        """
        
        return db.execute_query(query, (days, min_count))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    analyzer = CircuitBreakerAnalyzer()
    results = analyzer.check_circuit_breakers()
    
    print("\n=== Circuit Breaker Analysis ===")
    print(f"\nUpper Circuit Stocks ({len(results['upper_circuit'])}):")
    for stock in results['upper_circuit']:
        print(f"  {stock['symbol']}: {stock['price']} (+{stock['change_percent']:.2f}%)")
    
    print(f"\nLower Circuit Stocks ({len(results['lower_circuit'])}):")
    for stock in results['lower_circuit']:
        print(f"  {stock['symbol']}: {stock['price']} ({stock['change_percent']:.2f}%)")
