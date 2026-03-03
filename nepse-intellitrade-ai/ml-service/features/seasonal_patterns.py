"""
Seasonal Pattern Detector for NEPSE IntelliTrade AI
Identifies recurring patterns based on Nepali calendar months and fiscal year cycles.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
from data.db_connector import db
import logging

logger = logging.getLogger(__name__)


class SeasonalPatternDetector:
    """
    Detect seasonal patterns in NEPSE stocks.
    NEPSE has strong fiscal year patterns (Chaitra/Baisakh, Ashad/Shrawan).
    """
    
    def __init__(self):
        # Nepali month mappings (approximate Gregorian equivalents)
        self.nepali_months = {
            1: 'Baisakh',    # Mid-Apr to Mid-May
            2: 'Jestha',     # Mid-May to Mid-Jun
            3: 'Ashad',      # Mid-Jun to Mid-Jul (FY End)
            4: 'Shrawan',    # Mid-Jul to Mid-Aug (FY Start)
            5: 'Bhadra',     # Mid-Aug to Mid-Sep
            6: 'Ashwin',     # Mid-Sep to Mid-Oct (Dashain)
            7: 'Kartik',     # Mid-Oct to Mid-Nov (Tihar)
            8: 'Mangsir',    # Mid-Nov to Mid-Dec
            9: 'Poush',      # Mid-Dec to Mid-Jan
            10: 'Magh',      # Mid-Jan to Mid-Feb
            11: 'Falgun',    # Mid-Feb to Mid-Mar
            12: 'Chaitra',   # Mid-Mar to Mid-Apr (AGM season)
        }
        
        # Known seasonal patterns for NEPSE
        self.seasonal_effects = {
            'Chaitra': {'effect': 'POSITIVE', 'reason': 'AGM/Dividend season', 'strength': 0.7},
            'Baisakh': {'effect': 'POSITIVE', 'reason': 'New Year momentum', 'strength': 0.5},
            'Ashad': {'effect': 'MIXED', 'reason': 'FY closing, profit booking', 'strength': 0.3},
            'Shrawan': {'effect': 'NEGATIVE', 'reason': 'FY start uncertainty', 'strength': 0.4},
            'Ashwin': {'effect': 'NEGATIVE', 'reason': 'Pre-Dashain liquidity', 'strength': 0.6},
            'Kartik': {'effect': 'POSITIVE', 'reason': 'Post-festival inflows', 'strength': 0.5},
        }
    
    def get_approximate_nepali_month(self, date: datetime) -> str:
        """Convert Gregorian date to approximate Nepali month"""
        month = date.month
        day = date.day
        
        # Approximate mapping
        if (month == 4 and day >= 14) or (month == 5 and day < 14):
            return 'Baisakh'
        elif (month == 5 and day >= 14) or (month == 6 and day < 14):
            return 'Jestha'
        elif (month == 6 and day >= 14) or (month == 7 and day < 16):
            return 'Ashad'
        elif (month == 7 and day >= 16) or (month == 8 and day < 16):
            return 'Shrawan'
        elif (month == 8 and day >= 16) or (month == 9 and day < 16):
            return 'Bhadra'
        elif (month == 9 and day >= 16) or (month == 10 and day < 16):
            return 'Ashwin'
        elif (month == 10 and day >= 16) or (month == 11 and day < 15):
            return 'Kartik'
        elif (month == 11 and day >= 15) or (month == 12 and day < 15):
            return 'Mangsir'
        elif (month == 12 and day >= 15) or (month == 1 and day < 14):
            return 'Poush'
        elif (month == 1 and day >= 14) or (month == 2 and day < 12):
            return 'Magh'
        elif (month == 2 and day >= 12) or (month == 3 and day < 14):
            return 'Falgun'
        else:
            return 'Chaitra'
    
    def get_historical_monthly_returns(self, symbol: str, years: int = 3) -> Dict:
        """Calculate average returns by month for a symbol"""
        query = """
            SELECT date, close
            FROM market_data
            WHERE symbol = %s
            AND date >= DATE_SUB(CURDATE(), INTERVAL %s YEAR)
            ORDER BY date
        """
        results = db.execute_query(query, (symbol, years))
        
        if not results:
            return {}
        
        df = pd.DataFrame(results)
        df['date'] = pd.to_datetime(df['date'])
        df['month'] = df['date'].dt.month
        df['return'] = df['close'].pct_change()
        
        monthly_returns = df.groupby('month')['return'].mean() * 100
        
        return {
            'symbol': symbol,
            'monthly_avg_returns': monthly_returns.to_dict(),
            'best_month': monthly_returns.idxmax(),
            'worst_month': monthly_returns.idxmin(),
            'best_return': round(monthly_returns.max(), 2),
            'worst_return': round(monthly_returns.min(), 2)
        }
    
    def get_current_seasonal_effect(self) -> Dict:
        """Get current seasonal effect based on Nepali month"""
        current_month = self.get_approximate_nepali_month(datetime.now())
        effect = self.seasonal_effects.get(current_month, {
            'effect': 'NEUTRAL', 'reason': 'No strong seasonal pattern', 'strength': 0
        })
        
        return {
            'nepali_month': current_month,
            'effect': effect['effect'],
            'reason': effect['reason'],
            'strength': effect['strength']
        }
    
    def detect_quarter_end_effect(self, symbol: str) -> Dict:
        """Detect if stock shows quarter-end patterns"""
        query = """
            SELECT date, close
            FROM market_data
            WHERE symbol = %s
            AND date >= DATE_SUB(CURDATE(), INTERVAL 2 YEAR)
            ORDER BY date
        """
        results = db.execute_query(query, (symbol,))
        
        if not results:
            return {'symbol': symbol, 'quarter_end_effect': 'UNKNOWN'}
        
        df = pd.DataFrame(results)
        df['date'] = pd.to_datetime(df['date'])
        df['day'] = df['date'].dt.day
        df['return'] = df['close'].pct_change()
        
        # Last 5 days of quarter (months 3, 6, 9, 12)
        df['is_quarter_end'] = (df['date'].dt.month.isin([3, 6, 9, 12])) & (df['day'] >= 25)
        
        quarter_end_returns = df[df['is_quarter_end']]['return'].mean() * 100
        normal_returns = df[~df['is_quarter_end']]['return'].mean() * 100
        
        if quarter_end_returns > normal_returns + 0.1:
            effect = 'POSITIVE'
        elif quarter_end_returns < normal_returns - 0.1:
            effect = 'NEGATIVE'
        else:
            effect = 'NEUTRAL'
        
        return {
            'symbol': symbol,
            'quarter_end_effect': effect,
            'quarter_end_avg_return': round(quarter_end_returns, 3),
            'normal_avg_return': round(normal_returns, 3)
        }
    
    def detect_day_of_week_effect(self, symbol: str) -> Dict:
        """Detect day-of-week patterns (Monday effect, Friday effect)"""
        query = """
            SELECT date, close
            FROM market_data
            WHERE symbol = %s
            AND date >= DATE_SUB(CURDATE(), INTERVAL 1 YEAR)
            ORDER BY date
        """
        results = db.execute_query(query, (symbol,))
        
        if not results:
            return {'symbol': symbol, 'day_effects': {}}
        
        df = pd.DataFrame(results)
        df['date'] = pd.to_datetime(df['date'])
        df['day_name'] = df['date'].dt.day_name()
        df['return'] = df['close'].pct_change()
        
        day_returns = df.groupby('day_name')['return'].mean() * 100
        
        return {
            'symbol': symbol,
            'day_effects': day_returns.to_dict(),
            'best_day': day_returns.idxmax(),
            'worst_day': day_returns.idxmin()
        }
    
    def get_seasonal_score(self, symbol: str) -> float:
        """
        Get a score (0-100) based on seasonal factors for signal integration.
        Higher = favorable seasonal period.
        """
        current = self.get_current_seasonal_effect()
        
        score = 50
        
        # Seasonal effect
        if current['effect'] == 'POSITIVE':
            score += current['strength'] * 30
        elif current['effect'] == 'NEGATIVE':
            score -= current['strength'] * 30
        
        # Historical pattern for this month
        historical = self.get_historical_monthly_returns(symbol)
        if historical:
            current_month = datetime.now().month
            month_return = historical.get('monthly_avg_returns', {}).get(current_month, 0)
            
            if month_return > 1:
                score += 15
            elif month_return < -1:
                score -= 15
        
        return max(0, min(100, score))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    detector = SeasonalPatternDetector()
    
    print("=== Current Seasonal Effect ===")
    effect = detector.get_current_seasonal_effect()
    print(f"Month: {effect['nepali_month']}, Effect: {effect['effect']}")
    print(f"Reason: {effect['reason']}")
