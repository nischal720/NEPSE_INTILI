import pandas as pd
import numpy as np
from features.technical_indicators import TechnicalIndicators
import pytest

def test_roc():
    data = pd.Series([100, 105, 110, 108, 112])
    roc = TechnicalIndicators.calculate_roc(data, period=1)
    assert len(roc) == 5
    assert pd.isna(roc.iloc[0])
    assert roc.iloc[1] == 5.0
    assert roc.iloc[2] == (110 - 105) / 105 * 100

def test_bb_width():
    upper = pd.Series([110, 120])
    lower = pd.Series([90, 80])
    middle = pd.Series([100, 100])
    bbw = TechnicalIndicators.calculate_bb_width(upper, lower, middle)
    assert bbw.iloc[0] == 20.0
    assert bbw.iloc[1] == 40.0

def test_all_indicators_structure():
    df = pd.DataFrame({
        'open': np.random.rand(50) * 100,
        'high': np.random.rand(50) * 100 + 10,
        'low': np.random.rand(50) * 100 - 10,
        'close': np.random.rand(50) * 100,
        'volume': np.random.randint(1000, 10000, 50)
    })
    result = TechnicalIndicators.calculate_all_indicators(df)
    
    expected_cols = [
        'ema_20', 'atr_14', 'rsi_14', 'macd', 'macd_signal', 'macd_histogram',
        'vwap', 'bb_upper', 'bb_middle', 'bb_lower', 'bb_width',
        'volume_ratio', 'volume_breakout', 'roc_12', 'mfi_14', 'adx_14'
    ]
    
    for col in expected_cols:
        assert col in result.columns
        assert not result[col].isna().all()

if __name__ == "__main__":
    pytest.main([__file__])
