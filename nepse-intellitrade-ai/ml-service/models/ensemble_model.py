"""
Ensemble Model for NEPSE IntelliTrade AI
Combines XGBoost, LSTM, and Random Forest for robust predictions.
"""

import numpy as np
import pandas as pd
import pickle
import os
import json
from typing import Dict, List, Tuple
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.preprocessing import LabelEncoder
import logging

logger = logging.getLogger(__name__)

# Import other models
from models.trend_classifier import TrendClassifier
from data.data_processor import DataProcessor
from utils.config import settings

# Optional LSTM import
try:
    from models.two_stage_lstm import TwoStageLSTM, TF_AVAILABLE
except ImportError:
    TF_AVAILABLE = False
    TwoStageLSTM = None


class EnsembleModel:
    """
    Ensemble model combining multiple classifiers for robust trend prediction.
    Uses soft voting to combine XGBoost, Random Forest, and optionally LSTM.
    """
    
    def __init__(self, model_version: str = "v1.0"):
        self.model_version = model_version
        self.label_encoder = LabelEncoder()
        
        # Initialize component models
        self.xgb_classifier = TrendClassifier(model_version=model_version)
        self.rf_model = None
        self.lstm_model = None
        
        # Ensemble weights (can be tuned based on backtest performance)
        self.weights = {
            'xgboost': 0.45,
            'random_forest': 0.35,
            'lstm': 0.20
        }
        
        # Feature columns (same as TrendClassifier for consistency)
        self.feature_columns = [
            # Technical Indicators
            'ema_20', 'rsi_14', 'macd_histogram', 'vwap', 
            'bb_upper', 'bb_middle', 'bb_lower', 'bb_width', 'atr_14',
            'volume_ratio', 'volume_breakout', 'roc_12', 'mfi_14', 'adx_14',
            # Fundamental Ratios
            'eps', 'pe_ratio', 'pb_ratio', 'roe', 'graham_discount',
            'pe_relative', 'pb_relative',
            # Floorsheet Intelligence
            'accumulation_score', 'whale_buy_ratio', 'broker_concentration'
        ]
        
        self.is_trained = False
    
    def _build_random_forest(self) -> RandomForestClassifier:
        """Build Random Forest classifier"""
        # Try to load tuned parameters
        tuned_params = {}
        path = os.path.join('models', 'tuned_params.json')
        if os.path.exists(path):
            with open(path, 'r') as f:
                params_file = json.load(f)
                tuned_params = params_file.get('random_forest', {})

        if tuned_params:
            logger.info("Using tuned hyperparameters for Random Forest")
            return RandomForestClassifier(**tuned_params)
        
        return RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        )
    
    def prepare_training_data(self, symbols: list, lookback_days: int = 365) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare training data from multiple symbols"""
        all_features = []
        all_labels = []
        
        for symbol in symbols:
            try:
                features = DataProcessor.prepare_features(symbol, lookback_days)
                
                if len(features) < 30:
                    continue
                
                # Ensure all columns exist
                for col in self.feature_columns:
                    if col not in features.columns:
                        features[col] = 0
                
                # Calculate target (5-day future return for trend)
                features['future_return'] = features['close'].shift(-5) / features['close'] - 1
                features = features.dropna(subset=['future_return'])
                
                # Label trends
                def label_trend(ret):
                    if ret > 0.02:
                        return 'BULLISH'
                    elif ret < -0.02:
                        return 'BEARISH'
                    return 'SIDEWAYS'
                
                features['trend_label'] = features['future_return'].apply(label_trend)
                
                X = features[self.feature_columns]
                y = features['trend_label']
                
                all_features.append(X)
                all_labels.append(y)
                
            except Exception as e:
                logger.warning(f"Error processing {symbol}: {e}")
                continue
        
        if not all_features:
            raise ValueError("No valid training data")
        
        X_combined = pd.concat(all_features, ignore_index=True)
        y_combined = pd.concat(all_labels, ignore_index=True)
        
        return X_combined, y_combined
    
    def train(self, symbols: list = None, lookback_days: int = 365):
        """Train the ensemble model"""
        if symbols is None:
            # Get all symbols with technical indicators
            from data.db_connector import db
            query = """
                SELECT DISTINCT ti.symbol 
                FROM technical_indicators ti
                JOIN company_info ci ON ti.symbol = ci.symbol
                WHERE ci.sector NOT IN ('Mutual Fund', 'Promoter')
            """
            symbols = [row['symbol'] for row in db.execute_query(query)]
        
        logger.info(f"Training ensemble on {len(symbols)} symbols...")
        
        # Prepare data
        X, y = self.prepare_training_data(symbols, lookback_days)
        y_encoded = self.label_encoder.fit_transform(y)
        
        logger.info(f"Training data: {len(X)} samples")
        
        # 1. Train XGBoost
        logger.info("Training XGBoost...")
        # TrendClassifier.train expects a DataFrame with features and 'trend_label'
        training_df = X.copy()
        training_df['trend_label'] = y
        self.xgb_classifier.train(training_df)
        
        # 2. Train Random Forest
        logger.info("Training Random Forest...")
        self.rf_model = self._build_random_forest()
        self.rf_model.fit(X, y_encoded)
        
        # 3. Train LSTM (if available)
        if TF_AVAILABLE and TwoStageLSTM:
            logger.info("Training Two-Stage LSTM...")
            self.lstm_model = TwoStageLSTM()
            try:
                # TwoStageLSTM uses its own complex preparation
                X_train, y_train, X_val, y_val = self.lstm_model.prepare_training_data(symbols[:200], lookback_days)
                self.lstm_model.train(X_train, y_train, X_val, y_val, epochs=50) # Use default 50
            except Exception as e:
                logger.warning(f"LSTM training failed: {e}")
                self.lstm_model = None
        
        self.is_trained = True
        logger.info("Ensemble training complete!")
    
    def predict(self, features: pd.DataFrame) -> Dict:
        """
        Generate ensemble prediction by combining all models.
        Returns weighted average of predictions.
        """
        if not self.is_trained:
            # Try to load models
            self.load_models()
        
        predictions = {}
        confidences = {}
        
        # 1. XGBoost prediction
        try:
            xgb_pred = self.xgb_classifier.predict(features)
            predictions['xgboost'] = xgb_pred['trend_class']
            confidences['xgboost'] = xgb_pred['confidence']
        except:
            predictions['xgboost'] = 'SIDEWAYS'
            confidences['xgboost'] = 50
        
        # 2. Random Forest prediction
        if self.rf_model:
            try:
                # Prepare features
                X = features[self.feature_columns].iloc[-1:].copy()
                for col in self.feature_columns:
                    if col not in X.columns:
                        X[col] = 0
                X = X.fillna(0)
                
                rf_proba = self.rf_model.predict_proba(X)[0]
                rf_pred_idx = np.argmax(rf_proba)
                predictions['random_forest'] = self.label_encoder.inverse_transform([rf_pred_idx])[0]
                confidences['random_forest'] = rf_proba[rf_pred_idx] * 100
            except:
                predictions['random_forest'] = 'SIDEWAYS'
                confidences['random_forest'] = 50
        else:
            predictions['random_forest'] = 'SIDEWAYS'
            confidences['random_forest'] = 50
        
        # 3. LSTM prediction
        if self.lstm_model and TF_AVAILABLE:
            try:
                lstm_pred = self.lstm_model.predict(features)
                # Map Two-Stage outputs to Cluster labels
                if lstm_pred['has_move']:
                    if lstm_pred['direction'] == 'UP':
                        predictions['lstm'] = 'BULLISH'
                    elif lstm_pred['direction'] == 'DOWN':
                        predictions['lstm'] = 'BEARISH'
                    else:
                        predictions['lstm'] = 'SIDEWAYS'
                else:
                    predictions['lstm'] = 'SIDEWAYS'
                    
                confidences['lstm'] = lstm_pred['move_confidence'] if lstm_pred['has_move'] else 50.0
            except:
                predictions['lstm'] = 'SIDEWAYS'
                confidences['lstm'] = 50
        else:
            predictions['lstm'] = 'SIDEWAYS'
            confidences['lstm'] = 50
        
        # Weighted voting
        final_prediction = self._weighted_vote(predictions, confidences)
        
        return final_prediction
    
    def _weighted_vote(self, predictions: Dict, confidences: Dict) -> Dict:
        """Combine predictions using weighted voting"""
        # Score each class
        class_scores = {'BULLISH': 0, 'BEARISH': 0, 'SIDEWAYS': 0}
        
        for model, pred in predictions.items():
            weight = self.weights.get(model, 0.33)
            conf = confidences.get(model, 50) / 100
            
            class_scores[pred] += weight * conf
        
        # Normalize
        total = sum(class_scores.values())
        if total > 0:
            for cls in class_scores:
                class_scores[cls] /= total
        
        # Get winner
        winner = max(class_scores, key=class_scores.get)
        final_confidence = class_scores[winner] * 100
        
        return {
            'trend_class': winner,
            'confidence': round(final_confidence, 2),
            'model_votes': predictions,
            'model_confidences': {k: round(v, 2) for k, v in confidences.items()},
            'class_probabilities': {k: round(v * 100, 2) for k, v in class_scores.items()}
        }
    
    def save_models(self, path: str = None):
        """Save all ensemble models"""
        if path is None:
            path = os.path.join(settings.MODEL_PATH, f"ensemble_{self.model_version}")
        
        os.makedirs(path, exist_ok=True)
        
        # Save XGBoost
        self.xgb_classifier.save_model()
        
        # Save Random Forest
        if self.rf_model:
            with open(os.path.join(path, "rf_model.pkl"), 'wb') as f:
                pickle.dump(self.rf_model, f)
        
        # Save Label Encoder
        with open(os.path.join(path, "label_encoder.pkl"), 'wb') as f:
            pickle.dump(self.label_encoder, f)
        
        # Save LSTM
        if self.lstm_model:
            self.lstm_model.save_model()
        
        logger.info(f"Ensemble models saved to {path}")
    
    def load_models(self, path: str = None):
        """Load all ensemble models"""
        if path is None:
            path = os.path.join(settings.MODEL_PATH, f"ensemble_{self.model_version}")
        
        try:
            # Load XGBoost
            self.xgb_classifier.load_model()
            
            # Load Random Forest
            rf_path = os.path.join(path, "rf_model.pkl")
            if os.path.exists(rf_path):
                with open(rf_path, 'rb') as f:
                    self.rf_model = pickle.load(f)
            
            # Load Label Encoder
            le_path = os.path.join(path, "label_encoder.pkl")
            if os.path.exists(le_path):
                with open(le_path, 'rb') as f:
                    self.label_encoder = pickle.load(f)
            
            # Load LSTM
            if TF_AVAILABLE and TwoStageLSTM:
                self.lstm_model = TwoStageLSTM()
                if not self.lstm_model.load_model():
                    self.lstm_model = None
            
            self.is_trained = True
            logger.info("Ensemble models loaded successfully")
            return True
            
        except Exception as e:
            logger.warning(f"Could not load ensemble models: {e}")
            return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    ensemble = EnsembleModel()
    print("Ensemble Model initialized.")
    print(f"TensorFlow available: {TF_AVAILABLE}")
