"""
Index Correlation & Beta Analyzer for NEPSE IntelliTrade AI
Calculates stock correlation with NEPSE index and beta values.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date
from typing import Dict, List, Tuple
from data.db_connector import db
import logging

logger = logging.getLogger(__name__)


class IndexAnalyzer:
    """
    Analyze stock correlation with NEPSE index.
    Calculates beta, correlation, and identifies defensive vs aggressive stocks.
    """
    
    def __init__(self):
        self.index_symbol = 'NEPSE'  # Main index
    
    def get_index_data(self, days: int = 252, target_date: date = None) -> pd.DataFrame:
        """Get NEPSE index historical data"""
        if target_date is None: target_date = date.today()
        query = """
            SELECT date, value as index_close
            FROM index_data
            WHERE index_name = 'NEPSE'
            AND date <= %s AND date >= DATE_SUB(%s, INTERVAL %s DAY)
            ORDER BY date
        """
        results = db.execute_query(query, (target_date, target_date, days))
        return pd.DataFrame(results) if results else pd.DataFrame()
    
    def get_stock_data(self, symbol: str, days: int = 252, target_date: date = None) -> pd.DataFrame:
        """Get stock price data"""
        if target_date is None: target_date = date.today()
        query = """
            SELECT date, close
            FROM market_data
            WHERE symbol = %s
            AND date <= %s AND date >= DATE_SUB(%s, INTERVAL %s DAY)
            ORDER BY date
        """
        results = db.execute_query(query, (symbol, target_date, target_date, days))
        return pd.DataFrame(results) if results else pd.DataFrame()
    
    def calculate_beta(self, symbol: str, days: int = 252, target_date: date = None) -> Dict:
        """
        Calculate stock beta relative to NEPSE index.
        """
        index_df = self.get_index_data(days, target_date)
        stock_df = self.get_stock_data(symbol, days, target_date)
        
        if index_df.empty or stock_df.empty:
            return {'symbol': symbol, 'beta': 1.0, 'correlation': 0, 'r_squared': 0}
        
        # Merge on date
        merged = pd.merge(stock_df, index_df, on='date', how='inner')
        
        if len(merged) < 20:
            return {'symbol': symbol, 'beta': 1.0, 'correlation': 0, 'r_squared': 0}
        
        # Calculate returns
        merged['stock_return'] = merged['close'].pct_change()
        merged['index_return'] = merged['index_close'].pct_change()
        merged = merged.dropna()
        
        if len(merged) < 20:
            return {'symbol': symbol, 'beta': 1.0, 'correlation': 0, 'r_squared': 0}
        
        # Calculate beta using covariance
        covariance = np.cov(merged['stock_return'], merged['index_return'])[0, 1]
        market_variance = np.var(merged['index_return'])
        
        beta = covariance / market_variance if market_variance > 0 else 1.0
        
        # Calculate correlation
        correlation = merged['stock_return'].corr(merged['index_return'])
        
        # R-squared (how much of stock movement explained by index)
        r_squared = correlation ** 2
        
        return {
            'symbol': symbol,
            'beta': round(beta, 3),
            'correlation': round(correlation, 3),
            'r_squared': round(r_squared, 3),
            'stock_type': self._classify_stock(beta, correlation)
        }

    def get_market_regime(self, days: int = 20, target_date: date = None) -> Dict:
        """Determine current market regime based on index behavior AND Breadth"""
        if target_date is None: target_date = date.today()
        index_df = self.get_index_data(days, target_date)
        
        if index_df.empty or len(index_df) < 5:
            return {'regime': 'UNKNOWN', 'trend': 0, 'volatility': 0}
        
        # Calculate returns
        returns = index_df['index_close'].pct_change().dropna()
        
        # Trend (average return * 100)
        trend = returns.mean() * 100
        
        # Volatility (std dev * 100)
        volatility = returns.std() * 100
        
        # Get Breadth for latest day
        last_date = index_df['date'].iloc[-1].strftime('%Y-%m-%d')
        breadth = self.get_market_breadth(last_date)
        
        # Determine regime
        regime = 'SIDEWAYS'
        
        if trend > 0.1:
            if breadth['ad_ratio'] > 1.0:
                regime = 'BULL_CONFIRMED' # Price Up + Breadth Up
            else:
                regime = 'BULL_WEAK (Possible Divergence)' # Price Up + Breadth Down
        elif trend < -0.1:
            if breadth['ad_ratio'] < 1.0:
                regime = 'BEAR_CONFIRMED' # Price Down + Breadth Down
            else:
                regime = 'BEAR_WEAK (Accumulation?)' # Price Down + Breadth Up
        
        # Overwrite with Volatility info
        if volatility > 1.5:
            regime += " (VOLATILE)"
        
        return {
            'regime': regime,
            'trend_pct': round(trend, 3),
            'volatility_pct': round(volatility, 3),
            'breadth_status': breadth['status'],
            'ad_ratio': breadth['ad_ratio'],
            'period_days': days
        }
    
    def get_market_breadth(self, date_str: str = None) -> Dict:
        """
        Calculate Market Breadth (Advance-Decline Ratio) for a specific date.
        
        Rules:
        - AD Ratio > 1.0: Bullish (More stocks rising than falling)
        - AD Ratio < 1.0: Bearish (More stocks falling than rising)
        - AD Ratio > 2.0: Strong Bullish Thrust
        """
        try:
            if not date_str:
                # Use string for DB query if provided, otherwise today
                date_str = date.today().strftime('%Y-%m-%d')
                
            # Get all market data for that specific day
            # We use this to count advances vs declines
            query = """
                SELECT symbol, open, close 
                FROM market_data 
                WHERE date = %s
            """
            results = db.execute_query(query, (date_str,))
            
            if not results:
                return {'ad_ratio': 1.0, 'advances': 0, 'declines': 0, 'status': 'STALE'}
                
            advances = 0
            declines = 0
            unchanged = 0
            
            for row in results:
                try:
                    op = float(row['open'])
                    cl = float(row['close'])
                    if cl > op: advances += 1
                    elif cl < op: declines += 1
                    else: unchanged += 1
                except:
                    continue
            
            ad_ratio = advances / declines if declines > 0 else (advances if advances > 0 else 1.0)
            
            status = 'NEUTRAL'
            if ad_ratio > 1.5: status = 'BULLISH_THRUST'
            elif ad_ratio > 1.0: status = 'BULLISH'
            elif ad_ratio < 0.5: status = 'BEARISH_PANIC'
            elif ad_ratio < 1.0: status = 'BEARISH'
            
            return {
                'ad_ratio': round(ad_ratio, 2),
                'advances': advances,
                'declines': declines,
                'unchanged': unchanged,
                'status': status
            }
        except Exception as e:
            logger.error(f"Error calculating market breadth: {e}")
            return {'ad_ratio': 1.0, 'advances': 0, 'declines': 0, 'status': 'ERROR'}

    def _classify_stock(self, beta: float, correlation: float) -> str:
        """Classify stock based on its risk/reward profile relative to index"""
        if correlation < 0.3:
            return "NON_CORRELATED (Idiosyncratic)"
        
        if beta > 1.2:
            return "AGGRESSIVE (High Beta)"
        elif beta < 0.8:
            return "DEFENSIVE (Low Beta)"
        else:
            return "MARKET_TRACKER"

    def get_relative_strength(self, symbol: str, days: int = 20) -> float:
        """
        Calculate relative strength vs index.
        > 1 = outperforming index
        < 1 = underperforming index
        """
        index_df = self.get_index_data(days)
        stock_df = self.get_stock_data(symbol, days)
        
        if index_df.empty or stock_df.empty or len(index_df) < 5:
            return 1.0
        
        # Calculate period returns
        index_return = (index_df['index_close'].iloc[-1] / index_df['index_close'].iloc[0]) - 1
        stock_return = (stock_df['close'].iloc[-1] / stock_df['close'].iloc[0]) - 1
        
        if index_return == 0:
            return 1.0
        
        # Relative strength ratio
        rs = (1 + stock_return) / (1 + index_return)
        
        return round(rs, 3)
    
    def get_correlation_score(self, symbol: str) -> float:
        """
        Get a score (0-100) based on index correlation for signal integration.
        Adjusts based on market regime.
        """
        beta_data = self.calculate_beta(symbol)
        regime = self.get_market_regime()
        rs = self.get_relative_strength(symbol)
        
        score = 50
        
        # In bull market, prefer high beta
        if 'BULL' in regime['regime']:
            if beta_data['beta'] > 1.2:
                score += 15
            elif beta_data['beta'] < 0.8:
                score -= 10
        # In bear market, prefer low beta
        elif 'BEAR' in regime['regime']:
            if beta_data['beta'] < 0.8:
                score += 15
            elif beta_data['beta'] > 1.2:
                score -= 10
        
        # Bonus for outperforming
        if rs > 1.05:
            score += 10
        elif rs < 0.95:
            score -= 10
        
        return max(0, min(100, score))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    analyzer = IndexAnalyzer()
    
    # Test
    print("=== Market Regime ===")
    regime = analyzer.get_market_regime()
    print(f"Regime: {regime['regime']}, Trend: {regime['trend_pct']}%")
    
    print("\n=== Sample Beta Calculation ===")
    beta = analyzer.calculate_beta("NABIL")
    print(f"NABIL Beta: {beta['beta']}, Type: {beta['stock_type']}")
