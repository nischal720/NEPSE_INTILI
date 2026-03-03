import numpy as np
import pandas as pd
from typing import Tuple, Dict

class TechnicalIndicators:
    """Calculate technical indicators for stock data"""
    
    @staticmethod
    def calculate_ema(data: pd.Series, period: int) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_macd(data: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate MACD, Signal, and Histogram"""
        ema_fast = data.ewm(span=fast, adjust=False).mean()
        ema_slow = data.ewm(span=slow, adjust=False).mean()
        macd = ema_fast - ema_slow
        macd_signal = macd.ewm(span=signal, adjust=False).mean()
        macd_histogram = macd - macd_signal
        return macd, macd_signal, macd_histogram
    
    @staticmethod
    def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high_low = high - low
        high_close = abs(high - close.shift())
        low_close = abs(low - close.shift())
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        return atr
    
    @staticmethod
    def calculate_volume_ratio(volume: pd.Series, period: int = 20) -> pd.Series:
        """Calculate volume ratio vs moving average"""
        vol_ma = volume.rolling(window=period).mean()
        volume_ratio = volume / vol_ma
        return volume_ratio
    
    @staticmethod
    def calculate_vwap(df: pd.DataFrame) -> pd.Series:
        """Calculate Volume Weighted Average Price (VWAP)"""
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        tp_v = typical_price * df['volume']
        return tp_v.cumsum() / df['volume'].cumsum()
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.Series, period: int = 20, num_std: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate Bollinger Bands (Upper, Middle, Lower)"""
        middle = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        upper = middle + (num_std * std)
        lower = middle - (num_std * std)
        return upper, middle, lower
    
    @staticmethod
    def calculate_volume_breakout(volume: pd.Series, period: int = 20, threshold: float = 1.5) -> pd.Series:
        """Identify volume breakout (volume > 1.5x of moving average)"""
        vol_ma = volume.rolling(window=period).mean()
        # Return 1 for breakout, 0 otherwise
        return (volume > vol_ma * threshold).astype(int)

    @staticmethod
    def calculate_roc(data: pd.Series, period: int = 12) -> pd.Series:
        """Calculate Rate of Change"""
        return ((data - data.shift(period)) / data.shift(period)) * 100

    @staticmethod
    def calculate_mfi(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Money Flow Index"""
        # Ensure float to avoid Decimal issues
        high, low, close, volume = high.astype(float), low.astype(float), close.astype(float), volume.astype(float)
        typical_price = (high + low + close) / 3
        money_flow = typical_price * volume
        
        positive_flow = pd.Series(0.0, index=high.index)
        negative_flow = pd.Series(0.0, index=high.index)
        
        diff = typical_price.diff()
        positive_flow[diff > 0] = money_flow[diff > 0]
        negative_flow[diff < 0] = money_flow[diff < 0]
        
        m_ratio = positive_flow.rolling(window=period).sum() / negative_flow.rolling(window=period).sum()
        return 100 - (100 / (1 + m_ratio))

    @staticmethod
    def calculate_adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Average Directional Index"""
        plus_dm = high.diff()
        minus_dm = low.diff()
        
        plus_dm[plus_dm < 0] = 0
        plus_dm[plus_dm < minus_dm] = 0
        
        minus_dm[minus_dm < 0] = 0
        minus_dm[minus_dm < plus_dm] = 0
        
        tr = pd.concat([
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs()
        ], axis=1).max(axis=1)
        
        atr = tr.rolling(window=period).mean()
        
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return adx

    @staticmethod
    def calculate_bb_width(upper: pd.Series, lower: pd.Series, middle: pd.Series) -> pd.Series:
        """Calculate Bollinger Band Width %"""
        return ((upper - lower) / middle) * 100

    @staticmethod
    def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators for a dataframe"""
        result = df.copy()
        
        # Fundamental/Core indicators
        result['ema_20'] = TechnicalIndicators.calculate_ema(df['close'], 20)
        result['atr_14'] = TechnicalIndicators.calculate_atr(df['high'], df['low'], df['close'])
        
        # 1. RSI
        result['rsi_14'] = TechnicalIndicators.calculate_rsi(df['close'])
        
        # 2. MACD
        macd, macd_signal, macd_histogram = TechnicalIndicators.calculate_macd(df['close'])
        result['macd'] = macd
        result['macd_signal'] = macd_signal
        result['macd_histogram'] = macd_histogram
        
        # 3. VWAP
        result['vwap'] = TechnicalIndicators.calculate_vwap(df)
        
        # 4. Bollinger Bands
        bb_upper, bb_middle, bb_lower = TechnicalIndicators.calculate_bollinger_bands(df['close'])
        result['bb_upper'] = bb_upper
        result['bb_middle'] = bb_middle
        result['bb_lower'] = bb_lower
        result['bb_width'] = TechnicalIndicators.calculate_bb_width(bb_upper, bb_lower, bb_middle)
        
        # 5. Volume Breakout (Ratio + Binary flag)
        result['volume_ratio'] = TechnicalIndicators.calculate_volume_ratio(df['volume'])
        result['volume_breakout'] = TechnicalIndicators.calculate_volume_breakout(df['volume'])
        
        # 6. Advanced Quant Features
        result['roc_12'] = TechnicalIndicators.calculate_roc(df['close'])
        
        # For MFI and ADX, we need to pass df sometimes or ensure series are correct
        try:
            h, l, c, v = df['high'].astype(float), df['low'].astype(float), df['close'].astype(float), df['volume'].astype(float)
            typical_price = (h + l + c) / 3
            money_flow = typical_price * v
            diff = typical_price.diff()
            pos_flow = pd.Series(0.0, index=df.index)
            neg_flow = pd.Series(0.0, index=df.index)
            pos_flow[diff > 0] = money_flow[diff > 0]
            neg_flow[diff < 0] = money_flow[diff < 0]
            m_ratio = pos_flow.rolling(window=14).sum() / neg_flow.rolling(window=14).sum()
            result['mfi_14'] = 100 - (100 / (1 + m_ratio))
        except:
            result['mfi_14'] = 50

        result['adx_14'] = TechnicalIndicators.calculate_adx(df['high'], df['low'], df['close'])
        
        return result
