import numpy as np
import pandas as pd
import pickle
import os
import json
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from data.data_processor import DataProcessor
from utils.config import settings
import logging

logger = logging.getLogger(__name__)

class TrendClassifier:
    """XGBoost model for trend classification"""
    
    def __init__(self, model_version: str = "v1.0"):
        self.model_version = model_version
        self.model = None
        self.label_encoder = LabelEncoder()
        self.feature_columns = [
            # Technical Indicators
            'ema_20', 'rsi_14', 'macd_histogram', 'vwap', 
            'bb_upper', 'bb_middle', 'bb_lower', 'volume_ratio', 'volume_breakout',
            # Fundamental Ratios
            'eps', 'pe_ratio', 'pb_ratio', 'roe', 'graham_discount',
            'pe_relative', 'pb_relative',
            # Floorsheet Intelligence
            'accumulation_score', 'whale_buy_ratio', 'broker_concentration',
            # Professional Features (10+ Year Vet)
            'ad_ratio', 'vsa_score'
        ]
        
    def prepare_training_data(self, symbols: list, lookback_days: int = 365):
        """Prepare training data from historical data"""
        all_data = []
        
        for symbol in symbols:
            try:
                features = DataProcessor.prepare_features(symbol, lookback_days)
                
                if len(features) < 30:
                    continue
                
                # Calculate future returns (5-day)
                features['future_return'] = features['close'].shift(-5) / features['close'] - 1
                
                # Create labels based on future returns
                def label_trend(ret):
                    if ret > 0.02:
                        return 'BULLISH'
                    elif ret < -0.02:
                        return 'BEARISH'
                    else:
                        return 'SIDEWAYS'
                
                features['trend_label'] = features['future_return'].apply(label_trend)
                
                # Drop rows with NaN
                features = features.dropna()
                
                all_data.append(features)
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
                continue
        
        if not all_data:
            raise ValueError("No training data available")
        
        combined_data = pd.concat(all_data, ignore_index=True)
        return combined_data
    
    def train(self, training_data: pd.DataFrame):
        """Train the trend classification model"""
        X = training_data[self.feature_columns]
        y = training_data['trend_label']
        
        # Convert all feature columns to numeric (float) type
        # This is necessary because data_processor might return object dtype after merge operations
        for col in self.feature_columns:
            X[col] = pd.to_numeric(X[col], errors='coerce')
        
        # Fill any remaining NaN values with 0
        X = X.fillna(0)
        
        # Encode labels to numeric (BEARISH=0, BULLISH=1, SIDEWAYS=2)
        y_encoded = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        
        # Try to load tuned parameters
        tuned_params = {}
        path = os.path.join('models', 'tuned_params.json')
        if os.path.exists(path):
            with open(path, 'r') as f:
                params_file = json.load(f)
                tuned_params = params_file.get('xgboost', {})
        
        # Train XGBoost model
        if tuned_params:
            logger.info("Using tuned hyperparameters for XGBoost")
            self.model = XGBClassifier(**tuned_params)
        else:
            self.model = XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                use_label_encoder=False,
                eval_metric='mlogloss'
            )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Decode predictions for classification report
        y_test_labels = self.label_encoder.inverse_transform(y_test)
        y_pred_labels = self.label_encoder.inverse_transform(y_pred)
        
        logger.info(f"Model trained with accuracy: {accuracy:.4f}")
        logger.info(f"\n{classification_report(y_test_labels, y_pred_labels)}")
        
        return accuracy
    
    def predict(self, features: pd.DataFrame) -> dict:
        """Predict trend for given features"""
        if self.model is None:
            raise ValueError("Model not trained or loaded")
        
        # Get latest data point
        latest_features = features[self.feature_columns].iloc[-1:].copy()
        
        # Convert to numeric type (same as in training)
        for col in self.feature_columns:
            latest_features[col] = pd.to_numeric(latest_features[col], errors='coerce')
        
        # Fill NaN with 0
        latest_features = latest_features.fillna(0)
        
        # Predict
        prediction = self.model.predict(latest_features)[0]
        probabilities = self.model.predict_proba(latest_features)[0]
        
        # Decode prediction from numeric to label
        prediction_label = self.label_encoder.inverse_transform([prediction])[0]
        
        # Get confidence (max probability)
        confidence = max(probabilities) * 100
        
        # Get class names from label encoder
        class_names = self.label_encoder.classes_
        
        return {
            "trend_class": prediction_label,
            "confidence": round(confidence, 2),
            "probabilities": {
                class_name: round(prob * 100, 2)
                for class_name, prob in zip(class_names, probabilities)
            }
        }
    
    def save_model(self, path: str = None):
        """Save trained model and label encoder"""
        if path is None:
            path = os.path.join(settings.MODEL_PATH, f"trend_classifier_{self.model_version}.pkl")
        
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        save_data = {
            'model': self.model,
            'label_encoder': self.label_encoder
        }
        
        with open(path, 'wb') as f:
            pickle.dump(save_data, f)
        
        logger.info(f"Model and Label Encoder saved to {path}")
    
    def load_model(self, path: str = None):
        """Load trained model and label encoder"""
        if path is None:
            path = os.path.join(settings.MODEL_PATH, f"trend_classifier_{self.model_version}.pkl")
        
        if os.path.exists(path):
            with open(path, 'rb') as f:
                save_data = pickle.load(f)
                
            if isinstance(save_data, dict):
                self.model = save_data.get('model')
                self.label_encoder = save_data.get('label_encoder')
            else:
                # Fallback for old models that only saved the model object
                self.model = save_data
                logger.warning("Loaded old-style model without label encoder. Prediction might fail.")
                
            logger.info(f"Model loaded from {path}")
        else:
            raise FileNotFoundError(f"Model not found at {path}")
