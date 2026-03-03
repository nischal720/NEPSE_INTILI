import pandas as pd
import numpy as np
from data.db_connector import db
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class DataProcessor:
    """Process and prepare data for ML models"""
    
    @staticmethod
    def get_market_data(symbol: str, days: int = 60) -> pd.DataFrame:
        """Fetch market data for a symbol"""
        query = """
            SELECT symbol, date, open, high, low, close, volume, ltp
            FROM market_data
            WHERE symbol = %s
            ORDER BY date DESC
            LIMIT %s
        """
        results = db.execute_query(query, (symbol, days))
        df = pd.DataFrame(results)
        if not df.empty:
            # Ensure price columns are numeric floats
            price_cols = ['open', 'high', 'low', 'close', 'ltp', 'volume']
            for col in price_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').astype(float)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
        return df
    
    @staticmethod
    def get_technical_indicators(symbol: str, days: int = 60) -> pd.DataFrame:
        """Fetch technical indicators for a symbol"""
        query = """
            SELECT *
            FROM technical_indicators
            WHERE symbol = %s
            ORDER BY date DESC
            LIMIT %s
        """
        results = db.execute_query(query, (symbol, days))
        df = pd.DataFrame(results)
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
        return df
    
    @staticmethod
    def get_floorsheet_intelligence(symbol: str, days: int = 10) -> pd.DataFrame:
        """Fetch floorsheet intelligence for a symbol"""
        query = """
            SELECT *
            FROM floorsheet_intelligence
            WHERE symbol = %s
            ORDER BY date DESC
            LIMIT %s
        """
        results = db.execute_query(query, (symbol, days))
        df = pd.DataFrame(results)
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
        return df
    
    @staticmethod
    def get_index_data(days: int = 60) -> pd.DataFrame:
        """Fetch NEPSE index data"""
        query = """
            SELECT date, value as index_value, change_percent as index_change
            FROM index_data
            WHERE index_name = 'NEPSE'
            ORDER BY date DESC
            LIMIT %s
        """
        results = db.execute_query(query, (days,))
        df = pd.DataFrame(results)
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            # Calculate index RSI or other features
            df['index_rsi'] = 0.0 # Placeholder or calculate here
        return df

    @staticmethod
    def get_sentiment_history(symbol: str, days: int = 60) -> pd.DataFrame:
        """Fetch news sentiment history for a symbol"""
        query = """
            SELECT DATE(published_date) as date, AVG(sentiment_score) as sentiment_score
            FROM news_sentiment
            WHERE headline LIKE %s OR headline LIKE %s
            GROUP BY DATE(published_date)
            ORDER BY date DESC
            LIMIT %s
        """
        results = db.execute_query(query, (f"%{symbol}%", f"%{symbol.lower()}%", days))
        df = pd.DataFrame(results)
        if not df.empty:
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
        return df
    
    @staticmethod
    def get_fundamentals(symbol: str) -> Dict:
        """Fetch fundamental data for a symbol"""
        query = """
            SELECT *
            FROM fundamentals
            WHERE symbol = %s
            ORDER BY fiscal_year DESC
            LIMIT 1
        """
        results = db.execute_query(query, (symbol,))
        if results:
            return dict(results[0])
        return {}
    
    @staticmethod
    def prepare_features(symbol: str, days: int = 60) -> pd.DataFrame:
        """Prepare complete feature set for ML models including fundamentals"""
        # Get all data
        market_data = DataProcessor.get_market_data(symbol, days)
        
        if market_data.empty:
            return pd.DataFrame()
        
        # Ensure symbol is in market_data
        if 'symbol' not in market_data.columns:
            market_data['symbol'] = symbol
            
        tech_indicators = DataProcessor.get_technical_indicators(symbol, days)
        floorsheet = DataProcessor.get_floorsheet_intelligence(symbol, days)
        fundamentals = DataProcessor.get_fundamentals(symbol)
        
        # Start with market_data as base
        features = market_data.copy()
        
        # Merge technical indicators if available
        if not tech_indicators.empty and 'symbol' in tech_indicators.columns:
            features = features.merge(tech_indicators, on=['symbol', 'date'], how='left', suffixes=('', '_tech'))
        
        # Merge floorsheet intelligence if available
        if not floorsheet.empty and 'symbol' in floorsheet.columns:
            features = features.merge(floorsheet, on=['symbol', 'date'], how='left', suffixes=('', '_floor'))
        
        # Merge Index data
        index_data = DataProcessor.get_index_data(days)
        if not index_data.empty:
            features = features.merge(index_data, on='date', how='left')

        # Merge Sentiment
        sentiment_data = DataProcessor.get_sentiment_history(symbol, days)
        if not sentiment_data.empty:
            features = features.merge(sentiment_data, on='date', how='left')

        # Inject Market Breadth & VSA
        try:
             from features.index_analyzer import IndexAnalyzer
             ia = IndexAnalyzer()
             
             # Optimization: Bulk fetch breadths for unique dates
             unique_dates = features['date'].dt.strftime('%Y-%m-%d').unique()
             breadth_map = {}
             
             for d in unique_dates:
                 breadth = ia.get_market_breadth(d)
                 breadth_map[d] = breadth['ad_ratio']
                 
             features['ad_ratio'] = features['date'].dt.strftime('%Y-%m-%d').map(breadth_map).fillna(1.0)

        except Exception as e:
             features['ad_ratio'] = 1.0
        
        # Smart Money VSA (Volume Spread Analysis)
        # Calculate heuristics directly for ML features
        try:
             # Rolling metrics
             features['spread'] = features['high'] - features['low']
             features['body'] = (features['close'] - features['open']).abs()
             features['vol_ma'] = features['volume'].rolling(5).mean()
             features['vol_ratio'] = features['volume'] / features['vol_ma'].replace(0, 1)
             
             # Vectorized VSA Signals
             # Signal 1: Churn (High Vol + Small Body) -> Accumulation/Distribution
             churn_mask = (features['vol_ratio'] > 1.5) & (features['body'] < features['spread'] * 0.4)
             
             # Signal 2: Absorption (High Vol + Long Lower Wick)
             lower_wick = np.minimum(features['open'], features['close']) - features['low']
             absorb_mask = (lower_wick > features['spread'] * 0.5) & (features['vol_ratio'] > 1.2)
             
             # Signal 3: Climax (Ultra Vol + Big Spread)
             climax_mask = (features['vol_ratio'] > 2.5) & (features['body'] > features['spread'] * 0.7)
             
             # Composite Score: +10 for Bullish VSA, -10 for Bearish
             features['vsa_score'] = 0.0
             features.loc[churn_mask, 'vsa_score'] += 10 # Activity is good
             features.loc[absorb_mask, 'vsa_score'] += 15 # Bullish absorption
             features.loc[climax_mask, 'vsa_score'] -= 10 # Blowing off top
             
             # Clean up temp columns if needed, but ML might like them
             # available for feature selection later.
        except Exception as e:
             # logger.warning(f"Error calculating VSA features: {e}")
             features['vsa_score'] = 0.0

        # Add fundamental features (forward-filled for all dates)
        if fundamentals:
            # Get sector average for relative ratios
            sector_query = """
                SELECT AVG(pe_ratio) as sector_pe, AVG(pb_ratio) as sector_pb
                FROM fundamentals f
                JOIN company_info c ON f.symbol = c.symbol
                WHERE c.sector = (SELECT sector FROM company_info WHERE symbol = %s)
            """
            from data.db_connector import db
            sector_avg = db.execute_query(sector_query, (symbol,))
            
            sector_pe = sector_avg[0]['sector_pe'] if sector_avg and sector_avg[0]['sector_pe'] else 15
            sector_pb = sector_avg[0]['sector_pb'] if sector_avg and sector_avg[0]['sector_pb'] else 2
            
            # Add fundamental columns
            features['eps'] = float(fundamentals.get('eps', 0) or 0)
            features['pe_ratio'] = float(fundamentals.get('pe_ratio', 0) or 0)
            features['pb_ratio'] = float(fundamentals.get('pb_ratio', 0) or 0)
            features['roe'] = float(fundamentals.get('roe', 0) or 0)
            features['graham_number'] = float(fundamentals.get('graham_number', 0) or 0)
            
            # Sector-relative ratios
            features['pe_relative'] = features['pe_ratio'] - float(sector_pe) if not features.empty and features['pe_ratio'].iloc[0] > 0 else 0
            features['pb_relative'] = features['pb_ratio'] - float(sector_pb) if not features.empty and features['pb_ratio'].iloc[0] > 0 else 0
            
            # Graham Number vs Price
            if not features.empty and features['graham_number'].iloc[0] > 0:
                features['graham_discount'] = (features['graham_number'] - features['close']) / features['close'] * 100
            else:
                features['graham_discount'] = 0
        
        # Merged data might have missing columns if fundamentals/tech indicators aren't available
        # Ensure all expected fundamental columns are present
        required_fundamental_cols = [
            'eps', 'pe_ratio', 'pb_ratio', 'roe', 'graham_number', 
            'pe_relative', 'pb_relative', 'graham_discount'
        ]
        for col in required_fundamental_cols:
            if col not in features.columns:
                features[col] = 0.0

        # Also ensure technical indicators and floorsheet columns are present
        required_other_cols = [
            'ema_20', 'rsi_14', 'macd_histogram', 'vwap', 
            'bb_upper', 'bb_middle', 'bb_lower', 'bb_width', 'atr_14',
            'volume_ratio', 'volume_breakout', 'roc_12', 'mfi_14', 'adx_14',
            'accumulation_score', 'whale_buy_ratio', 'broker_concentration',
            'index_value', 'index_change', 'index_rsi', 'sentiment_score',
            'ad_ratio', 'vsa_score' # Added new features
        ]
        for col in required_other_cols:
            if col not in features.columns:
                features[col] = 0.0

        # Convert all columns except 'symbol' and 'date' to numeric float
        for col in features.columns:
            if col not in ['symbol', 'date']:
                # Ensure we handle Decimal and other objects by converting to float
                features[col] = pd.to_numeric(features[col], errors='coerce').astype(float)
                
        # Final safety cast for all numeric columns to float64
        numeric_cols = features.select_dtypes(include=[np.number, 'object']).columns
        for col in numeric_cols:
            if col not in ['symbol', 'date']:
                # Filter out strings that can't be cast
                try:
                    features[col] = features[col].astype(float)
                except:
                    pass
                
        # Fill NaN values
        features = features.ffill().fillna(0.0)
        
        return features
