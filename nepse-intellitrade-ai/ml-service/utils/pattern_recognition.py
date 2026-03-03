import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class PatternRecognizer:
    """
    Professional Chart Pattern Recognition Engine.
    Detects Reversal, Continuation, and Candlestick patterns.
    """
    
    def __init__(self, lookback: int = 60):
        self.lookback = lookback

    def identify_patterns(self, df: pd.DataFrame) -> Dict[str, List[Dict]]:
        """
        Identify all patterns in the dataframe.
        Expects df with columns: open, high, low, close, volume.
        """
        if df.empty or len(df) < 30:
            return {}

        patterns = {
            'candlestick': self._detect_candlesticks(df),
            'chart_patterns': self._detect_chart_patterns(df),
            'support_resistance': self._detect_support_resistance(df)
        }
        return patterns

    # =========================================================================
    # CANDLESTICK PATTERNS
    # =========================================================================
    
    def _detect_candlesticks(self, df: pd.DataFrame) -> List[Dict]:
        """Detect advanced candlestick patterns"""
        patterns = []
        
        # We only really care about the last few candles for immediate signals
        # But we need history for trend context.
        # Let's analyze the last 3 candles.
        curr = df.iloc[-1]
        prev = df.iloc[-2]
        prev2 = df.iloc[-3]
        
        # Calculate candle attributes
        def body_size(row): return abs(row['close'] - row['open'])
        def is_bullish(row): return row['close'] > row['open']
        def is_bearish(row): return row['close'] < row['open']
        def lower_wick(row): return min(row['open'], row['close']) - row['low']
        def upper_wick(row): return row['high'] - max(row['open'], row['close'])
        
        avg_body = np.mean([body_size(df.iloc[i]) for i in range(-10, -1)])
        
        # 1. HAMMER (Reversal)
        # Small body, long lower wick (2x body), little/no upper wick, found in downtrend.
        if (lower_wick(curr) > 2 * body_size(curr)) and \
           (upper_wick(curr) < 0.5 * body_size(curr)) and \
           (curr['close'] < df.iloc[-10]['close']): # Simple downtrend check
            patterns.append({'name': 'Hammer', 'type': 'BULLISH', 'confidence': 75})

        # 2. SHOOTING STAR (Reversal)
        # Inverted Hammer at top of trend.
        if (upper_wick(curr) > 2 * body_size(curr)) and \
           (lower_wick(curr) < 0.5 * body_size(curr)) and \
           (curr['close'] > df.iloc[-10]['close']):
            patterns.append({'name': 'Shooting Star', 'type': 'BEARISH', 'confidence': 75})

        # 3. BULLISH ENGULFING
        if is_bearish(prev) and is_bullish(curr) and \
           (curr['open'] < prev['close']) and (curr['close'] > prev['open']):
             patterns.append({'name': 'Bullish Engulfing', 'type': 'BULLISH', 'confidence': 85})

        # 4. BEARISH ENGULFING
        if is_bullish(prev) and is_bearish(curr) and \
           (curr['open'] > prev['close']) and (curr['close'] < prev['open']):
             patterns.append({'name': 'Bearish Engulfing', 'type': 'BEARISH', 'confidence': 85})

        # 5. MORNING STAR (3-candle bullish reversal)
        if is_bearish(prev2) and \
           (body_size(prev) < avg_body * 0.5) and \
           is_bullish(curr) and (curr['close'] > (prev2['open'] + prev2['close'])/2):
            patterns.append({'name': 'Morning Star', 'type': 'BULLISH', 'confidence': 90})

        # 6. DOJI (Indecision)
        if body_size(curr) < (avg_body * 0.1):
            patterns.append({'name': 'Doji', 'type': 'NEUTRAL', 'confidence': 60})

        return patterns

    # =========================================================================
    # CHART PATTERNS (Head & Shoulders, Double Top/Bottom)
    # =========================================================================

    def _detect_chart_patterns(self, df: pd.DataFrame) -> List[Dict]:
        """Detect macro chart patterns based on local extrema"""
        patterns = []
        closes = df['close'].values
        
        # Find local peaks and troughs with order 5
        from scipy.signal import argrelextrema
        peaks = argrelextrema(closes, np.greater, order=5)[0]
        troughs = argrelextrema(closes, np.less, order=5)[0]
        
        if len(peaks) < 3 or len(troughs) < 3:
            return patterns

        # 1. DOUBLE TOP (Bearish)
        # Last two peaks are similar height, separated by a trough
        last_peaks = peaks[-2:]
        if len(last_peaks) == 2:
            p1, p2 = last_peaks
            v1, v2 = closes[p1], closes[p2]
            
            # Check price similarity (within 2%)
            if abs(v1 - v2) / v1 < 0.02:
                # Check timeframe (peaks shouldn't be too close)
                if (p2 - p1) > 5: 
                    patterns.append({
                        'name': 'Double Top', 
                        'type': 'BEARISH', 
                        'confidence': 80,
                        'price_level': float((v1+v2)/2)
                    })

        # 2. DOUBLE BOTTOM (Bullish)
        last_troughs = troughs[-2:]
        if len(last_troughs) == 2:
            t1, t2 = last_troughs
            v1, v2 = closes[t1], closes[t2]
            
            if abs(v1 - v2) / v1 < 0.02:
                 if (t2 - t1) > 5:
                    patterns.append({
                        'name': 'Double Bottom', 
                        'type': 'BULLISH', 
                        'confidence': 80,
                        'price_level': float((v1+v2)/2)
                    })

        # 3. HEAD AND SHOULDERS (Bearish)
        # Left Shoulder, Head (Higher), Right Shoulder (Lower/Equal to Left)
        if len(peaks) >= 3:
            ls, h, rs = peaks[-3:]
            v_ls, v_h, v_rs = closes[ls], closes[h], closes[rs]
            
            # Head must be highest
            if v_h > v_ls and v_h > v_rs:
                # Shoulders roughly equal (within 5%)
                if abs(v_ls - v_rs) / v_ls < 0.05:
                    patterns.append({
                        'name': 'Head and Shoulders', 
                        'type': 'BEARISH', 
                        'confidence': 90,
                        'neckline': float(closes[h]) # Rough approx
                    })

        return patterns

    # =========================================================================
    # SUPPORT & RESISTANCE
    # =========================================================================

    def _detect_support_resistance(self, df: pd.DataFrame) -> List[Dict]:
        """Identify key Support and Resistance levels using Volume Profile + Pivots"""
        levels = []
        
        # Simple Pivot Points (High/Low concentration)
        price_counts = df['close'].round(0).value_counts()
        significant_prices = price_counts[price_counts > 3].index.tolist()
        
        # Filter close levels
        significant_prices.sort()
        merged_levels = []
        if significant_prices:
            curr_level = significant_prices[0]
            for price in significant_prices[1:]:
                if price - curr_level < (curr_level * 0.01): # Within 1%
                    continue
                merged_levels.append(curr_level)
                curr_level = price
            merged_levels.append(curr_level)
        
        current_price = df['close'].iloc[-1]
        
        for level in merged_levels:
            if level > current_price:
                levels.append({'type': 'RESISTANCE', 'price': float(level)})
            else:
                levels.append({'type': 'SUPPORT', 'price': float(level)})
                
        # Pick closest 2 support and 2 resistance
        supports = sorted([l for l in levels if l['type']=='SUPPORT'], key=lambda x: x['price'])[-2:]
        resistances = sorted([l for l in levels if l['type']=='RESISTANCE'], key=lambda x: x['price'])[:2]
        
        return supports + resistances

if __name__ == "__main__":
    # Test block
    logging.basicConfig(level=logging.INFO)
    data = {
        'open': [100, 102, 101, 105, 108, 107, 106, 110, 115, 114],
        'high': [102, 104, 103, 108, 110, 109, 108, 115, 120, 116],
        'low':  [99, 101, 100, 104, 106, 105, 104, 109, 113, 110],
        'close': [101, 103, 102, 107, 109, 106, 105, 114, 114, 111],
        'volume': [1000]*10
    }
    df = pd.DataFrame(data)
    pr = PatternRecognizer()
    print(pr.identify_patterns(df))
