import pandas as pd
import numpy as np
from typing import Dict, List
from data.db_connector import db
from datetime import datetime, timedelta, date
import logging

logger = logging.getLogger(__name__)

class SectorIntelligence:
    """Analyze sector performance and rotation in NEPSE"""
    
    def __init__(self):
        self.lookback_days = 20 # ~1 month of trading days
    
    def get_sector_performance(self, target_date: date = None) -> pd.DataFrame:
        """Calculate performance and relative strength for all sectors"""
        try:
            if target_date is None: target_date = date.today()
            
            # Fetch recent index data for all sectors and NEPSE relative to target_date
            query = """
                SELECT index_name, date, value 
                FROM index_data 
                WHERE date <= %s AND date >= %s
                ORDER BY date ASC
            """
            end_dt = target_date
            start_dt = end_dt - timedelta(days=self.lookback_days * 2)
            
            rows = db.execute_query(query, (end_dt, start_dt))
            
            if not rows:
                return pd.DataFrame()
            
            df = pd.DataFrame(rows)
            
            # Pivot to get date as index and sectors as columns
            pivot_df = df.pivot(index='date', columns='index_name', values='value')
            
            if pivot_df.empty:
                return pd.DataFrame()
                
            # Calculate returns
            returns_df = pivot_df.pct_change(periods=min(5, len(pivot_df)-1)).fillna(0).iloc[-1] * 100 if len(pivot_df) > 1 else pd.Series(0, index=pivot_df.columns)
            long_returns_df = pivot_df.pct_change(periods=min(self.lookback_days, len(pivot_df)-1)).fillna(0).iloc[-1] * 100 if len(pivot_df) > 1 else pd.Series(0, index=pivot_df.columns)
            
            nepse_return = returns_df.get('NEPSE', 0)
            
            sector_stats = []
            for sector in pivot_df.columns:
                if sector == 'NEPSE' or pd.isna(sector):
                    continue
                    
                # Relative strength vs NEPSE
                sector_return = float(returns_df.get(sector, 0))
                relative_strength = sector_return - nepse_return
                
                long_return = float(long_returns_df.get(sector, 0))
                
                sector_stats.append({
                    'sector': sector,
                    'weekly_return': sector_return,
                    'monthly_return': long_return,
                    'relative_strength': float(relative_strength),
                    'momentum_score': float(relative_strength * 0.7 + sector_return * 0.3)
                })
            
            if not sector_stats:
                return pd.DataFrame()
                
            return pd.DataFrame(sector_stats).sort_values('momentum_score', ascending=False)
            
        except Exception as e:
            logger.error(f"Error calculating sector performance: {e}")
            return pd.DataFrame()

    def get_top_performing_sectors(self, top_n: int = 3) -> List[Dict]:
        """Get top N sectors by momentum score"""
        df = self.get_sector_performance()
        if df.empty:
            return []
        return df.head(top_n).to_dict('records')

    def get_sector_rotation_signal(self) -> str:
        """Determine if there is a clear sector rotation occurring"""
        df = self.get_sector_performance()
        if df.empty or len(df) < 2:
            return "NEUTRAL"
            
        # If top sectors have high momentum and high relative strength
        top_momentum = df['momentum_score'].iloc[0]
        if top_momentum > 5:
            return f"ACCUMULATING_{df['sector'].iloc[0].upper()}"
        elif top_momentum < -5:
            return "GENERAL_DISTRIBUTION"
            
        return "STABLE"

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    intelligence = SectorIntelligence()
    print("Sector Performance Matrix:")
    print(intelligence.get_sector_performance())
    print("\nRotation Signal:", intelligence.get_sector_rotation_signal())
