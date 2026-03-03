"""
LSTM Sequential Price Predictor for NEPSE
Uses historical sequences to predict price direction over 5 days.
"""

import numpy as np
import pandas as pd
import os
import pickle
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

# TensorFlow imports with fallback
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, load_model
    from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
    from sklearn.preprocessing import MinMaxScaler
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    logger.warning("TensorFlow not installed. LSTM features will be disabled.")

from data.data_processor import DataProcessor
from utils.config import settings


class LSTMPredictor:
    """LSTM model for sequential price direction prediction"""
    
    def __init__(self, sequence_length: int = 30, model_version: str = "v1.0"):
        self.sequence_length = sequence_length
        self.model_version = model_version
        self.model = None
        self.scaler = MinMaxScaler() if TF_AVAILABLE else None
        
        # Features for LSTM (subset that makes sense for sequences)
        self.feature_columns = [
            'open', 'high', 'low', 'close', 'volume',
            'ema_20', 'ema_50', 'rsi_14', 'macd_histogram', 'atr',
            'accumulation_score', 'whale_buy_ratio'
        ]
    
    def _create_sequences(self, data: np.ndarray, targets: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Create sliding window sequences for LSTM"""
        X, y = [], []
        for i in range(len(data) - self.sequence_length):
            X.append(data[i:i + self.sequence_length])
            y.append(targets[i + self.sequence_length])
        return np.array(X), np.array(y)
    
    def _build_model(self, input_shape: Tuple) -> 'Sequential':
        """Build LSTM architecture"""
        model = Sequential([
            LSTM(64, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            BatchNormalization(),
            
            LSTM(32, return_sequences=False),
            Dropout(0.2),
            BatchNormalization(),
            
            Dense(16, activation='relu'),
            Dense(3, activation='softmax')  # BULLISH, BEARISH, SIDEWAYS
        ])
        
        model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        return model
    
    def prepare_training_data(self, symbols: list, lookback_days: int = 365) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare sequential training data from multiple symbols"""
        if not TF_AVAILABLE:
            raise RuntimeError("TensorFlow not installed")
        
        all_X, all_y = [], []
        
        for symbol in symbols:
            try:
                features = DataProcessor.prepare_features(symbol, lookback_days)
                
                if len(features) < self.sequence_length + 10:
                    continue
                
                # Ensure all columns exist
                for col in self.feature_columns:
                    if col not in features.columns:
                        features[col] = 0
                
                # Calculate target (5-day future return)
                features['future_return'] = features['close'].shift(-5) / features['close'] - 1
                
                # Label: 0=BEARISH, 1=SIDEWAYS, 2=BULLISH
                def label_trend(ret):
                    if pd.isna(ret): return None
                    if ret > 0.02: return 2
                    elif ret < -0.02: return 0
                    return 1
                
                features['label'] = features['future_return'].apply(label_trend)
                features = features.dropna(subset=['label'])
                
                if len(features) < self.sequence_length + 5:
                    continue
                
                # Extract feature matrix
                X_data = features[self.feature_columns].values
                y_data = features['label'].values
                
                # Scale features
                X_scaled = self.scaler.fit_transform(X_data)
                
                # Create sequences
                X_seq, y_seq = self._create_sequences(X_scaled, y_data)
                all_X.append(X_seq)
                all_y.append(y_seq)
                
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
                continue
        
        if not all_X:
            raise ValueError("No valid training data")
        
        return np.vstack(all_X), np.concatenate(all_y)
    
    def train(self, X: np.ndarray, y: np.ndarray, epochs: int = 50, batch_size: int = 32):
        """Train the LSTM model"""
        if not TF_AVAILABLE:
            raise RuntimeError("TensorFlow not installed")
        
        # Split data
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # Build model
        self.model = self._build_model((X.shape[1], X.shape[2]))
        
        # Callbacks
        early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        
        # Train
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=[early_stop],
            verbose=1
        )
        
        # Evaluate
        val_loss, val_acc = self.model.evaluate(X_val, y_val, verbose=0)
        logger.info(f"LSTM trained - Val Accuracy: {val_acc:.4f}")
        
        return history
    
    def predict(self, features: pd.DataFrame) -> Dict:
        """Predict trend for given features"""
        if not TF_AVAILABLE or self.model is None:
            return {'trend_class': 'NEUTRAL', 'confidence': 50.0}
        
        try:
            # Ensure columns exist
            for col in self.feature_columns:
                if col not in features.columns:
                    features[col] = 0
            
            # Get last sequence_length rows
            if len(features) < self.sequence_length:
                return {'trend_class': 'NEUTRAL', 'confidence': 50.0}
            
            X_data = features[self.feature_columns].iloc[-self.sequence_length:].values
            X_scaled = self.scaler.transform(X_data)
            X_seq = X_scaled.reshape(1, self.sequence_length, len(self.feature_columns))
            
            # Predict
            probs = self.model.predict(X_seq, verbose=0)[0]
            pred_class = np.argmax(probs)
            
            class_map = {0: 'BEARISH', 1: 'SIDEWAYS', 2: 'BULLISH'}
            
            return {
                'trend_class': class_map[pred_class],
                'confidence': round(float(probs[pred_class]) * 100, 2),
                'probabilities': {
                    'BEARISH': round(float(probs[0]) * 100, 2),
                    'SIDEWAYS': round(float(probs[1]) * 100, 2),
                    'BULLISH': round(float(probs[2]) * 100, 2)
                }
            }
        except Exception as e:
            logger.error(f"LSTM prediction error: {e}")
            return {'trend_class': 'NEUTRAL', 'confidence': 50.0}
    
    def save_model(self, path: str = None):
        """Save LSTM model and scaler"""
        if not TF_AVAILABLE or self.model is None:
            return
        
        if path is None:
            path = os.path.join(settings.MODEL_PATH, f"lstm_{self.model_version}")
        
        os.makedirs(path, exist_ok=True)
        
        # Save Keras model
        self.model.save(os.path.join(path, "model.keras"))
        
        # Save scaler
        with open(os.path.join(path, "scaler.pkl"), 'wb') as f:
            pickle.dump(self.scaler, f)
        
        logger.info(f"LSTM model saved to {path}")
    
    def load_model(self, path: str = None):
        """Load LSTM model and scaler"""
        if not TF_AVAILABLE:
            return False
        
        if path is None:
            path = os.path.join(settings.MODEL_PATH, f"lstm_{self.model_version}")
        
        model_path = os.path.join(path, "model.keras")
        scaler_path = os.path.join(path, "scaler.pkl")
        
        if os.path.exists(model_path) and os.path.exists(scaler_path):
            self.model = load_model(model_path)
            with open(scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
            logger.info(f"LSTM model loaded from {path}")
            return True
        
        return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    if TF_AVAILABLE:
        lstm = LSTMPredictor()
        print("LSTM Predictor initialized. TensorFlow available.")
    else:
        print("TensorFlow not available. Install with: pip install tensorflow")
