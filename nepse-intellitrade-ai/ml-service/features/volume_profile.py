"""
Volume Profile Analyzer for NEPSE IntelliTrade AI
Identifies price levels with highest trading activity for better S/R detection.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from data.db_connector import db
import logging

logger = logging.getLogger(__name__)


class VolumeProfileAnalyzer:
    """
    Analyze volume distribution across price levels.
    Identifies Value Area, POC (Point of Control), and volume-based S/R.
    """
    
    def __init__(self, num_bins: int = 50):
        self.num_bins = num_bins  # Price level granularity
    
    def get_price_volume_data(self, symbol: str, days: int = 60) -> pd.DataFrame:
        """Get OHLCV data for volume profile calculation"""
        query = """
            SELECT date, open, high, low, close, volume
            FROM market_data
            WHERE symbol = %s 
            AND date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
            ORDER BY date
        """
        results = db.execute_query(query, (symbol, days))
        return pd.DataFrame(results) if results else pd.DataFrame()
    
    def calculate_volume_profile(self, symbol: str, days: int = 60) -> Dict:
        """
        Calculate volume profile with POC and Value Area.
        POC = Price level with most volume (strongest S/R)
        Value Area = Price range containing 70% of volume
        """
        df = self.get_price_volume_data(symbol, days)
        
        if df.empty or len(df) < 10:
            return {
                'symbol': symbol,
                'poc': 0,
                'value_area_high': 0,
                'value_area_low': 0,
                'volume_nodes': []
            }
        
        # Create price bins
        price_min = df['low'].min()
        price_max = df['high'].max()
        
        bins = np.linspace(price_min, price_max, self.num_bins + 1)
        bin_centers = (bins[:-1] + bins[1:]) / 2
        
        # Distribute volume across price range for each candle
        volume_at_price = np.zeros(self.num_bins)
        
        for _, row in df.iterrows():
            candle_low = row['low']
            candle_high = row['high']
            candle_volume = row['volume']
            
            # Find bins that this candle spans
            for i, (bin_low, bin_high) in enumerate(zip(bins[:-1], bins[1:])):
                # Check overlap
                overlap_low = max(candle_low, bin_low)
                overlap_high = min(candle_high, bin_high)
                
                if overlap_high > overlap_low:
                    # Proportional volume distribution
                    candle_range = candle_high - candle_low
                    if candle_range > 0:
                        overlap_ratio = (overlap_high - overlap_low) / candle_range
                        volume_at_price[i] += candle_volume * overlap_ratio
        
        # Find POC (highest volume price level)
        poc_index = np.argmax(volume_at_price)
        poc_price = bin_centers[poc_index]
        
        # Calculate Value Area (70% of total volume)
        total_volume = np.sum(volume_at_price)
        target_volume = total_volume * 0.70
        
        # Start from POC and expand outward
        accumulated_volume = volume_at_price[poc_index]
        low_idx = poc_index
        high_idx = poc_index
        
        while accumulated_volume < target_volume:
            # Check which side to expand
            low_vol = volume_at_price[low_idx - 1] if low_idx > 0 else 0
            high_vol = volume_at_price[high_idx + 1] if high_idx < len(volume_at_price) - 1 else 0
            
            if low_vol >= high_vol and low_idx > 0:
                low_idx -= 1
                accumulated_volume += low_vol
            elif high_idx < len(volume_at_price) - 1:
                high_idx += 1
                accumulated_volume += high_vol
            else:
                break
        
        value_area_low = bins[low_idx]
        value_area_high = bins[high_idx + 1]
        
        # Get top volume nodes (potential S/R levels)
        top_indices = np.argsort(volume_at_price)[-5:][::-1]
        volume_nodes = [
            {'price': round(bin_centers[i], 2), 'volume': round(volume_at_price[i], 0)}
            for i in top_indices
        ]
        
        return {
            'symbol': symbol,
            'poc': round(poc_price, 2),
            'value_area_high': round(value_area_high, 2),
            'value_area_low': round(value_area_low, 2),
            'current_price': float(df['close'].iloc[-1]),
            'volume_nodes': volume_nodes,
            'price_position': self._determine_position(
                float(df['close'].iloc[-1]), poc_price, value_area_low, value_area_high
            )
        }
    
    def _determine_position(self, current: float, poc: float, va_low: float, va_high: float) -> str:
        """Determine price position relative to value area"""
        if current > va_high:
            return 'ABOVE_VALUE'  # Potential overbought
        elif current < va_low:
            return 'BELOW_VALUE'  # Potential oversold/accumulation
        elif current > poc:
            return 'UPPER_VALUE'  # In upper value area
        else:
            return 'LOWER_VALUE'  # In lower value area
    
    def get_volume_support_resistance(self, symbol: str) -> Dict:
        """Get volume-based support and resistance levels"""
        profile = self.calculate_volume_profile(symbol)
        current = profile['current_price']
        nodes = profile['volume_nodes']
        
        supports = []
        resistances = []
        
        for node in nodes:
            if node['price'] < current:
                supports.append(node['price'])
            elif node['price'] > current:
                resistances.append(node['price'])
        
        # Also add POC and value area levels
        if profile['poc'] < current and profile['poc'] not in supports:
            supports.append(profile['poc'])
        if profile['poc'] > current and profile['poc'] not in resistances:
            resistances.append(profile['poc'])
        
        return {
            'symbol': symbol,
            'current_price': current,
            'volume_supports': sorted(supports, reverse=True)[:3],
            'volume_resistances': sorted(resistances)[:3],
            'poc': profile['poc'],
            'value_area': (profile['value_area_low'], profile['value_area_high'])
        }
    
    def get_volume_score(self, symbol: str) -> float:
        """
        Get a score (0-100) based on volume profile for signal integration.
        Higher = price is in favorable position relative to volume.
        """
        profile = self.calculate_volume_profile(symbol)
        position = profile['price_position']
        
        # Score based on position
        scores = {
            'BELOW_VALUE': 75,   # Potential buying opportunity
            'LOWER_VALUE': 60,   # Near support
            'UPPER_VALUE': 45,   # Near resistance
            'ABOVE_VALUE': 30,   # Potential overbought
        }
        
        return scores.get(position, 50)

    def analyze_smart_money_flow(self, symbol: str, days: int = 14) -> Dict:
        """
        Detect 'Smart Money' footprints using Volume Spread Analysis (VSA).
        Proxies:
        - Churn: High Volume + Low Spread (Accumulation/Distribution)
        - Climax: Ultra High Volume + High Spread (Reversal)
        - Absorption: High Volume + Long Wick (Limit Orders)
        """
        df = self.get_price_volume_data(symbol, days)
        if df.empty or len(df) < 5:
            return {'status': 'NEUTRAL', 'score': 0, 'reason': 'Insufficient Data'}
            
        # Calculate heuristics
        df['spread'] = df['high'] - df['low']
        df['body'] = abs(df['close'] - df['open'])
        df['avg_vol'] = df['volume'].rolling(5).mean()
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        vol_ratio = latest['volume'] / (latest['avg_vol'] if latest['avg_vol'] > 0 else 1)
        spread_avg = df['spread'].mean()
        
        score = 0
        reasons = []
        status = "NEUTRAL"
        
        # 1. CHURN (Hidden Accumulation/Distribution)
        # High Volume (>1.5x) but Tiny Body (<50% of Spread)
        # Interpretation: Big fight, usually reversal.
        if vol_ratio > 1.5 and latest['body'] < (latest['spread'] * 0.4):
            # If at support (low price relative to 10d), likely Accumulation
            if latest['close'] < df['close'].mean():
                status = "ACCUMULATION_CHURN"
                score = 20
                reasons.append(f"Smart Money Accumulation (Vol: {vol_ratio:.1f}x, Spread: Tight)")
            else:
                status = "DISTRIBUTION_CHURN"
                score = -20
                reasons.append(f"Smart Money Distribution (Vol: {vol_ratio:.1f}x, Spread: Tight)")
                
        # 2. ABSORPTION WICK (Limit Buy Testing)
        # Long Lower Wick (>50% of Spread) + High Volume
        lower_wick = min(latest['open'], latest['close']) - latest['low']
        if lower_wick > (latest['spread'] * 0.6) and vol_ratio > 1.2:
            status = "DEMAND_ABSORPTION"
            score = 25
            reasons.append("Demand Absorption (Long Lower Wick + Vol)")
            
        # 3. LOW VOL RETEST (Professional Bull Sign)
        # Price drops but volume dries up (<0.7x)
        if latest['close'] < prev['close'] and vol_ratio < 0.7:
             status = "NO_SUPPLY_PULLBACK"
             score = 15
             reasons.append("Review: No Supply on Pullback (Retail Selling)")
             
        return {
            'status': status,
            'score': score,
            'vol_ratio': round(vol_ratio, 2),
            'reason': " | ".join(reasons) if reasons else "Normal Activity"
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    analyzer = VolumeProfileAnalyzer()
    
    # Test with a symbol
    profile = analyzer.calculate_volume_profile("NABIL", days=60)
    print(f"POC: {profile['poc']}")
    print(f"Value Area: {profile['value_area_low']} - {profile['value_area_high']}")
    print(f"Position: {profile['price_position']}")
