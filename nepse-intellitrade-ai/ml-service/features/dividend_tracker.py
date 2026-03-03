"""
Dividend & Corporate Events Tracker for NEPSE IntelliTrade AI
Tracks dividends, bonus, AGM dates and their price impact.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from data.db_connector import db
import logging

logger = logging.getLogger(__name__)


class DividendTracker:
    """
    Track dividend announcements and their impact on stock prices.
    NEPSE stocks often move 10-20% around dividend announcements.
    """
    
    def __init__(self):
        # Historical impact multipliers
        self.impact_weights = {
            'BONUS': 1.5,      # Bonus shares have highest impact
            'CASH': 1.0,       # Cash dividend
            'MIXED': 1.3,      # Both bonus + cash
        }
    
    def get_dividend_history(self, symbol: str, years: int = 3) -> pd.DataFrame:
        """Get historical dividend data for a symbol"""
        query = """
            SELECT f.symbol, f.eps, f.dps, f.dividend_percent, f.book_value,
                   f.fiscal_year, f.updated_at
            FROM fundamentals f
            WHERE f.symbol = %s
            ORDER BY f.fiscal_year DESC
            LIMIT %s
        """
        results = db.execute_query(query, (symbol, years))
        return pd.DataFrame(results) if results else pd.DataFrame()
    
    def calculate_dividend_yield(self, symbol: str) -> Dict:
        """Calculate current dividend yield and payout ratio"""
        query = """
            SELECT f.dps, f.dividend_percent, f.eps, m.close as current_price
            FROM fundamentals f
            JOIN (
                SELECT symbol, close FROM market_data 
                WHERE symbol = %s ORDER BY date DESC LIMIT 1
            ) m ON f.symbol = m.symbol
            WHERE f.symbol = %s
        """
        result = db.execute_query(query, (symbol, symbol))
        
        if not result:
            return {'dividend_yield': 0, 'payout_ratio': 0}
        
        row = result[0]
        dps = float(row.get('dps') or row.get('dividend_percent') or 0)
        eps = float(row.get('eps') or 0)
        price = float(row.get('current_price') or 1)
        
        dividend_yield = (dps / price * 100) if price > 0 else 0
        payout_ratio = (dps / eps * 100) if eps > 0 else 0
        
        return {
            'symbol': symbol,
            'dps': dps,
            'current_price': price,
            'dividend_yield': round(dividend_yield, 2),
            'payout_ratio': round(payout_ratio, 2),
            'is_high_yield': dividend_yield > 5  # >5% is high yield
        }
    
    def get_upcoming_book_closures(self, days_ahead: int = 30) -> List[Dict]:
        """Get stocks with upcoming book closure dates"""
        # This would require a book_closure_dates table or scraping
        # For now, we'll use news detection as a proxy
        query = """
            SELECT DISTINCT n.symbol, n.title, n.published_date
            FROM news n
            WHERE (n.title LIKE '%book close%' OR n.title LIKE '%book closure%'
                   OR n.content LIKE '%book close%')
            AND n.published_date >= DATE_SUB(CURDATE(), INTERVAL 14 DAY)
            ORDER BY n.published_date DESC
        """
        results = db.execute_query(query)
        
        if not results:
            return []
        
        closures = []
        for row in results:
            closures.append({
                'symbol': row['symbol'],
                'headline': row['title'],
                'announced_date': row['published_date']
            })
        
        return closures
    
    def get_high_yield_stocks(self, min_yield: float = 4.0, sector: str = None) -> List[Dict]:
        """Get stocks with high dividend yields"""
        if sector:
            query = """
                SELECT f.symbol, c.name, c.sector, f.dps, f.eps,
                       (SELECT close FROM market_data WHERE symbol = f.symbol ORDER BY date DESC LIMIT 1) as price
                FROM fundamentals f
                JOIN company_info c ON f.symbol = c.symbol
                WHERE c.sector = %s AND f.dps > 0
            """
            results = db.execute_query(query, (sector,))
        else:
            query = """
                SELECT f.symbol, c.name, c.sector, f.dps, f.eps,
                       (SELECT close FROM market_data WHERE symbol = f.symbol ORDER BY date DESC LIMIT 1) as price
                FROM fundamentals f
                JOIN company_info c ON f.symbol = c.symbol
                WHERE f.dps > 0 AND c.sector != 'Mutual Fund'
            """
            results = db.execute_query(query)
        
        if not results:
            return []
        
        high_yield = []
        for row in results:
            dps = float(row.get('dps', 0) or 0)
            price = float(row.get('price', 1) or 1)
            
            if price > 0:
                div_yield = (dps / price) * 100
                if div_yield >= min_yield:
                    high_yield.append({
                        'symbol': row['symbol'],
                        'name': row['name'],
                        'sector': row['sector'],
                        'dps': dps,
                        'price': price,
                        'dividend_yield': round(div_yield, 2)
                    })
        
        # Sort by yield descending
        high_yield.sort(key=lambda x: x['dividend_yield'], reverse=True)
        return high_yield[:20]
    
    def get_dividend_impact_score(self, symbol: str) -> float:
        """
        Get a score (0-100) based on dividend factors for signal integration.
        Higher = more attractive dividend profile.
        """
        yield_data = self.calculate_dividend_yield(symbol)
        
        score = 50  # Base score
        
        # Add for high yield
        if yield_data['dividend_yield'] > 8:
            score += 25
        elif yield_data['dividend_yield'] > 5:
            score += 15
        elif yield_data['dividend_yield'] > 3:
            score += 8
        
        # Sustainable payout ratio (30-70% is healthy)
        payout = yield_data['payout_ratio']
        if 30 <= payout <= 70:
            score += 15
        elif payout > 100:
            score -= 10  # Unsustainable
        
        return max(0, min(100, score))
    
    def analyze_dividend_history(self, symbol: str) -> Dict:
        """Analyze dividend payment consistency"""
        history = self.get_dividend_history(symbol, years=5)
        
        if history.empty:
            return {
                'symbol': symbol,
                'years_of_data': 0,
                'consistency': 'UNKNOWN',
                'growth_trend': 'UNKNOWN'
            }
        
        # Check consistency
        years_with_dividend = len(history[history['dps'] > 0])
        total_years = len(history)
        
        if years_with_dividend == total_years:
            consistency = 'EXCELLENT'
        elif years_with_dividend >= total_years * 0.8:
            consistency = 'GOOD'
        elif years_with_dividend >= total_years * 0.5:
            consistency = 'MODERATE'
        else:
            consistency = 'POOR'
        
        return {
            'symbol': symbol,
            'years_of_data': total_years,
            'years_paid': years_with_dividend,
            'consistency': consistency
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    tracker = DividendTracker()
    
    print("=== High Yield Stocks ===")
    high_yield = tracker.get_high_yield_stocks(min_yield=4.0)
    for stock in high_yield[:10]:
        print(f"{stock['symbol']}: {stock['dividend_yield']}% yield")
