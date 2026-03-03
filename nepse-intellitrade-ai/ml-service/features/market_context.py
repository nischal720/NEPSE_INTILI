import pandas as pd
import numpy as np
from typing import Dict

class MarketContext:
    """Analyze market context and relative strength"""
    
    @staticmethod
    def calculate_market_trend(index_data: pd.DataFrame) -> Dict:
        """Calculate market (NEPSE index) trend"""
        if len(index_data) < 20:
            return {"trend": "NEUTRAL", "strength": 50}
        
        # Get latest EMA values
        ema_20 = index_data['value'].ewm(span=20, adjust=False).mean().iloc[-1]
        ema_50 = index_data['value'].ewm(span=50, adjust=False).mean().iloc[-1]
        current_value = index_data['value'].iloc[-1]
        
        # Calculate slope
        ema_20_slope = (ema_20 - index_data['value'].ewm(span=20, adjust=False).mean().iloc[-6]) / 5
        
        # Determine trend
        if current_value > ema_20 > ema_50 and ema_20_slope > 0:
            trend = "BULLISH"
            strength = min(100, 50 + abs(ema_20_slope) * 100)
        elif current_value < ema_20 < ema_50 and ema_20_slope < 0:
            trend = "BEARISH"
            strength = min(100, 50 + abs(ema_20_slope) * 100)
        else:
            trend = "NEUTRAL"
            strength = 50
        
        return {
            "trend": trend,
            "strength": strength,
            "current_value": float(current_value),
            "ema_20": float(ema_20),
            "ema_50": float(ema_50)
        }
    
    @staticmethod
    def calculate_market_breadth(market_data: pd.DataFrame) -> Dict:
        """Calculate market breadth (advancers vs decliners)"""
        if market_data.empty:
            return {"advancers": 0, "decliners": 0, "ratio": 1.0}
        
        advancers = len(market_data[market_data['change_percent'] > 0])
        decliners = len(market_data[market_data['change_percent'] < 0])
        ratio = advancers / max(decliners, 1)
        
        return {
            "advancers": advancers,
            "decliners": decliners,
            "unchanged": len(market_data) - advancers - decliners,
            "ratio": ratio
        }
    
    @staticmethod
    def calculate_sector_strength(symbol: str, sector_data: pd.DataFrame, index_data: pd.DataFrame) -> float:
        """Calculate sector relative strength vs index"""
        if sector_data.empty or index_data.empty:
            return 50.0
        
        # Get recent returns
        sector_return = (sector_data['value'].iloc[-1] - sector_data['value'].iloc[-20]) / sector_data['value'].iloc[-20]
        index_return = (index_data['value'].iloc[-1] - index_data['value'].iloc[-20]) / index_data['value'].iloc[-20]
        
        # Relative strength
        if index_return != 0:
            relative_strength = (sector_return / index_return) * 100
            return min(100, max(0, relative_strength))
        
        return 50.0
