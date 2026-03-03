"""
ATR-Based Volatility-Adjusted Labeling for NEPSE LSTM
Replaces fixed thresholds with adaptive ones based on market volatility
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict
import logging

logger = logging.getLogger(__name__)


class ATRLabeling:
    """
    Two-stage labeling system:
    1. MOVE vs NO-MOVE detection (binary)
    2. DIRECTION classification (UP vs DOWN) only for moves
    """
    
    def __init__(self, atr_period: int = 14, lookforward: int = 5, atr_multiplier: float = 1.5):
        """
        Args:
            atr_period: Period for ATR calculation (default: 14 days)
            lookforward: Days ahead to check for moves (default: 5)
            atr_multiplier: Multiplier for ATR threshold (1.0-2.0 range)
        """
        self.atr_period = atr_period
        self.lookforward = lookforward
        self.atr_multiplier = atr_multiplier
    
    @staticmethod
    def calculate_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Calculate Average True Range (ATR)
        
        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            period: ATR period
            
        Returns:
            Series with ATR values
        """
        # True Range components
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        
        # Maximum of the three
        ranges = pd.DataFrame({
            'hl': high_low,
            'hc': high_close,
            'lc': low_close
        })
        true_range = ranges.max(axis=1)
        
        # Average True Range
        atr = true_range.rolling(window=period, min_periods=1).mean()
        
        return atr
    
    def label_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply volatility-adjusted labeling to market data
        
        Args:
            df: DataFrame with OHLCV data
            
        Returns:
            DataFrame with added label columns:
                - atr: Average True Range
                - future_return: Return over lookforward period
                - future_return_pct: Return as percentage
                - move_threshold: Adaptive threshold based on ATR
                - is_move: Binary label (1 = MOVE, 0 = NO-MOVE)
                - direction: Direction label (1 = UP, -1 = DOWN, 0 = NO-MOVE)
                - direction_binary: For LSTM (1 = UP, 0 = DOWN, only for moves)
        """
        df = df.copy()
        
        # Calculate ATR
        df['atr'] = self.calculate_atr(df, self.atr_period)
        
        # Calculate future return over lookforward period
        df['future_return'] = (df['close'].shift(-self.lookforward) - df['close']) / df['close']
        df['future_return_pct'] = df['future_return'] * 100
        
        # Adaptive threshold based on ATR
        # Threshold = (ATR / Price) * Multiplier
        df['move_threshold'] = (df['atr'] / df['close']) * self.atr_multiplier
        
        # Stage 1: MOVE detection (binary)
        # A move occurs if abs(future_return) > move_threshold
        df['is_move'] = (np.abs(df['future_return']) > df['move_threshold']).astype(int)
        
        # Stage 2: DIRECTION (only for moves)
        df['direction'] = np.where(
            df['is_move'] == 1,
            np.where(df['future_return'] > 0, 1, -1),  # 1=UP, -1=DOWN
            0  # 0 = NO-MOVE (don't trade)
        )
        
        # Binary direction for LSTM (1=UP, 0=DOWN) - only meaningful when is_move=1
        df['direction_binary'] = np.where(df['direction'] == 1, 1, 0)
        
        # Drop rows with NaN (at the end due to shift)
        df = df[:-self.lookforward]
        
        return df
    
    def get_label_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Get statistics about label distribution
        
        Args:
            df: Labeled DataFrame
            
        Returns:
            Dictionary with label statistics
        """
        total = len(df)
        moves = df['is_move'].sum()
        no_moves = total - moves
        
        # Among moves, count UP vs DOWN
        ups = (df['direction'] == 1).sum()
        downs = (df['direction'] == -1).sum()
        
        return {
            'total_samples': total,
            'move_count': int(moves),
            'no_move_count': int(no_moves),
            'move_percentage': round(moves / total * 100, 2) if total > 0 else 0,
            'up_count': int(ups),
            'down_count': int(downs),
            'up_percentage': round(ups / moves * 100, 2) if moves > 0 else 0,
            'down_percentage': round(downs / moves * 100, 2) if moves > 0 else 0,
            'avg_threshold_pct': round(df['move_threshold'].mean() * 100, 2),
            'avg_move_magnitude': round(df[df['is_move'] == 1]['future_return_pct'].abs().mean(), 2) if moves > 0 else 0
        }
    
    def visualize_labels(self, df: pd.DataFrame, symbol: str = None) -> str:
        """
        Create a text visualization of labeling
        
        Args:
            df: Labeled DataFrame
            symbol: Stock symbol (optional)
            
        Returns:
            String with visualization
        """
        stats = self.get_label_statistics(df)
        
        title = f"ATR Labeling Statistics"
        if symbol:
            title += f" - {symbol}"
        
        viz = f"""
{title}
{'=' * 50}
Configuration:
  - ATR Period: {self.atr_period}
  - Lookforward: {self.lookforward} days
  - ATR Multiplier: {self.atr_multiplier}

Label Distribution:
  Total Samples: {stats['total_samples']}
  
  Stage 1 (MOVE Detection):
    - MOVE:    {stats['move_count']:4d} ({stats['move_percentage']:5.1f}%)
    - NO-MOVE: {stats['no_move_count']:4d} ({100-stats['move_percentage']:5.1f}%)
  
  Stage 2 (Direction, among moves):
    - UP:   {stats['up_count']:4d} ({stats['up_percentage']:5.1f}%)
    - DOWN: {stats['down_count']:4d} ({stats['down_percentage']:5.1f}%)

Threshold Info:
  - Avg Threshold: {stats['avg_threshold_pct']:.2f}%
  - Avg Move Size: {stats['avg_move_magnitude']:.2f}%

Recommendation:
  Target move percentage: 25-35%
  Current: {stats['move_percentage']:.1f}%
  {'✓ Good balance' if 25 <= stats['move_percentage'] <= 35 else '⚠ Consider adjusting ATR multiplier'}
"""
        return viz


def create_labeled_dataset(df: pd.DataFrame, 
                          atr_period: int = 14,
                          lookforward: int = 5,
                          atr_multiplier: float = 1.5,
                          verbose: bool = True) -> Tuple[pd.DataFrame, Dict]:
    """
    Convenience function to create labeled dataset
    
    Args:
        df: DataFrame with OHLCV data
        atr_period: ATR calculation period
        lookforward: Days ahead for labeling
        atr_multiplier: Threshold multiplier
        verbose: Print statistics
        
    Returns:
        Tuple of (labeled_df, statistics)
    """
    labeler = ATRLabeling(atr_period, lookforward, atr_multiplier)
    labeled_df = labeler.label_data(df)
    stats = labeler.get_label_statistics(labeled_df)
    
    if verbose:
        print(labeler.visualize_labels(labeled_df))
    
    return labeled_df, stats


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Create sample data
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=200, freq='D')
    
    sample_df = pd.DataFrame({
        'date': dates,
        'symbol': 'TEST',
        'open': 100 + np.random.randn(200).cumsum(),
        'high': 102 + np.random.randn(200).cumsum(),
        'low': 98 + np.random.randn(200).cumsum(),
        'close': 100 + np.random.randn(200).cumsum(),
        'volume': np.random.randint(10000, 100000, 200)
    })
    
    # Apply labeling
    labeled_df, stats = create_labeled_dataset(sample_df, verbose=True)
    
    print(f"\nFirst 10 labeled rows:")
    print(labeled_df[['date', 'close', 'atr', 'move_threshold', 'is_move', 'direction']].head(10))
