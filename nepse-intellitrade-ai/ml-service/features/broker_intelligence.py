"""
Broker Intelligence Analyzer
Analyzes broker trading patterns to identify smart money movements
"""
import pandas as pd
import numpy as np
from data.db_connector import db
import logging
from datetime import date, timedelta

logger = logging.getLogger(__name__)

class BrokerIntelligence:
    """Analyze broker trading patterns"""
    
    # Known smart money brokers in NEPSE
    SMART_BROKERS = ['1', '50', '58', '24', '42']  # Top institutional brokers
    
    def __init__(self):
        pass
    
    def analyze_broker_activity(self, symbol: str, days: int = 10) -> dict:
        """Analyze broker buy/sell patterns for a stock"""
        query = """
            SELECT 
                buyer_broker,
                seller_broker,
                quantity,
                rate,
                quantity * rate as value
            FROM floorsheet
            WHERE symbol = %s
            AND trade_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
        """
        
        results = db.execute_query(query, (symbol, days))
        
        if not results:
            return {'error': 'No floorsheet data found'}
        
        df = pd.DataFrame(results)
        
        # Aggregate by broker
        broker_stats = {}
        
        # Process buy side
        buy_agg = df.groupby('buyer_broker').agg({
            'quantity': 'sum',
            'value': 'sum'
        }).reset_index()
        
        for _, row in buy_agg.iterrows():
            broker = str(row['buyer_broker'])
            if broker not in broker_stats:
                broker_stats[broker] = {
                    'broker_id': broker,
                    'buy_quantity': 0,
                    'sell_quantity': 0,
                    'buy_value': 0,
                    'sell_value': 0
                }
            broker_stats[broker]['buy_quantity'] = int(row['quantity'])
            broker_stats[broker]['buy_value'] = float(row['value'])
        
        # Process sell side
        sell_agg = df.groupby('seller_broker').agg({
            'quantity': 'sum',
            'value': 'sum'
        }).reset_index()
        
        for _, row in sell_agg.iterrows():
            broker = str(row['seller_broker'])
            if broker not in broker_stats:
                broker_stats[broker] = {
                    'broker_id': broker,
                    'buy_quantity': 0,
                    'sell_quantity': 0,
                    'buy_value': 0,
                    'sell_value': 0
                }
            broker_stats[broker]['sell_quantity'] = int(row['quantity'])
            broker_stats[broker]['sell_value'] = float(row['value'])
        
        # Calculate net positions
        broker_list = []
        for broker_id, stats in broker_stats.items():
            net_qty = stats['buy_quantity'] - stats['sell_quantity']
            net_value = stats['buy_value'] - stats['sell_value']
            
            position_type = 'NEUTRAL'
            if net_qty > 0:
                position_type = 'ACCUMULATING'
            elif net_qty < 0:
                position_type = 'DISTRIBUTING'
            
            broker_list.append({
                'broker_id': broker_id,
                'is_smart_money': broker_id in self.SMART_BROKERS,
                'buy_quantity': stats['buy_quantity'],
                'sell_quantity': stats['sell_quantity'],
                'net_quantity': net_qty,
                'buy_value': stats['buy_value'],
                'sell_value': stats['sell_value'],
                'net_value': net_value,
                'position_type': position_type
            })
        
        # Sort by net value (absolute)
        broker_list.sort(key=lambda x: abs(x['net_value']), reverse=True)
        
        # Smart money analysis
        smart_money_trend = self._analyze_smart_money(broker_list)
        
        return {
            'symbol': symbol,
            'period_days': days,
            'brokers': broker_list[:20],  # Top 20
            'smart_money_trend': smart_money_trend,
            'total_brokers': len(broker_list)
        }
    
    def _analyze_smart_money(self, broker_list: list) -> dict:
        """Determine what smart money brokers are doing"""
        smart_brokers = [b for b in broker_list if b['is_smart_money']]
        
        if not smart_brokers:
            return {
                'trend': 'UNKNOWN',
                'confidence': 0,
                'note': 'No smart money activity detected'
            }
        
        total_smart_net = sum(b['net_quantity'] for b in smart_brokers)
        total_smart_value = sum(b['net_value'] for b in smart_brokers)
        
        if total_smart_net > 0:
            trend = 'ACCUMULATING'
        elif total_smart_net < 0:
            trend = 'DISTRIBUTING'
        else:
            trend = 'NEUTRAL'
        
        # Confidence based on value
        total_value = sum(abs(b['net_value']) for b in broker_list)
        smart_value_pct = (abs(total_smart_value) / total_value * 100) if total_value > 0 else 0
        
        confidence = min(100, int(smart_value_pct))
        
        return {
            'trend': trend,
            'net_quantity': total_smart_net,
            'net_value': total_smart_value,
            'confidence': confidence,
            'active_smart_brokers': [b['broker_id'] for b in smart_brokers]
        }
    
    def get_top_accumulated_stocks(self, days: int = 7) -> list:
        """Find stocks being accumulated by top brokers"""
        query = """
            SELECT 
                symbol,
                buyer_broker,
                SUM(quantity) as total_bought
            FROM floorsheet
            WHERE trade_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
            AND buyer_broker IN ('1', '50', '58', '24', '42')
            GROUP BY symbol, buyer_broker
            HAVING total_bought > 1000
            ORDER BY total_bought DESC
            LIMIT 50
        """
        
        results = db.execute_query(query, (days,))
        
        # Aggregate by symbol
        symbol_stats = {}
        for row in results:
            symbol = row['symbol']
            if symbol not in symbol_stats:
                symbol_stats[symbol] = {
                    'symbol': symbol,
                    'total_smart_buy': 0,
                    'smart_brokers_buying': []
                }
            symbol_stats[symbol]['total_smart_buy'] += row['total_bought']
            symbol_stats[symbol]['smart_brokers_buying'].append(row['buyer_broker'])
        
        stocks = list(symbol_stats.values())
        stocks.sort(key=lambda x: x['total_smart_buy'], reverse=True)
        
        return stocks[:20]
    
    def save_broker_activity(self, symbol: str, trade_date: date):
        """Save broker activity to database for a specific date"""
        analysis = self.analyze_broker_activity(symbol, days=1)
        
        if not analysis or 'error' in analysis or 'brokers' not in analysis:
            return
        
        for broker in analysis['brokers']:
            try:
                query = """
                    INSERT INTO broker_activity
                    (symbol, broker_id, trade_date, buy_quantity, sell_quantity,
                     net_quantity, buy_value, sell_value, net_value, position_type)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    buy_quantity = VALUES(buy_quantity),
                    sell_quantity = VALUES(sell_quantity),
                    net_quantity = VALUES(net_quantity),
                    buy_value = VALUES(buy_value),
                    sell_value = VALUES(sell_value),
                    net_value = VALUES(net_value),
                    position_type = VALUES(position_type)
                """
                
                db.execute_query(query, (
                    symbol,
                    broker['broker_id'],
                    trade_date,
                    broker['buy_quantity'],
                    broker['sell_quantity'],
                    broker['net_quantity'],
                    broker['buy_value'],
                    broker['sell_value'],
                    broker['net_value'],
                    broker['position_type']
                ))
            except Exception as e:
                logger.error(f"Error saving broker activity: {e}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    analyzer = BrokerIntelligence()
    
    # Test
    result = analyzer.analyze_broker_activity('NICA', days=10)
    
    print("\n=== Broker Intelligence for NICA ===")
    print(f"Smart Money Trend: {result['smart_money_trend']['trend']}")
    print(f"Confidence: {result['smart_money_trend']['confidence']}%")
    print(f"\nTop 5 Brokers:")
    for broker in result['brokers'][:5]:
        print(f"  Broker {broker['broker_id']}: Net Qty = {broker['net_quantity']}, "
              f"Position = {broker['position_type']}, Smart = {broker['is_smart_money']}")
