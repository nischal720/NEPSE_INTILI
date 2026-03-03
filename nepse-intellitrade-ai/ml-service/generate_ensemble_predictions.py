"""
Ensemble Prediction Generator
Generates robust market trend predictions using Ensemble Voting (XGBoost + Random Forest + Two-Stage LSTM)
"""

import logging
from typing import Dict, List
from datetime import datetime
import json

from models.ensemble_model import EnsembleModel
from data.data_processor import DataProcessor
from data.db_connector import db
from train_two_stage_lstm import get_top_symbols

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnsemblePredictionGenerator:
    """
    Generate predictions using Ensemble Model
    """
    
    def __init__(self, model_version: str = "v1.0"):
        self.model_version = model_version
        self.ensemble = EnsembleModel(model_version=model_version)
        
        # Load models
        if not self.ensemble.load_models():
            logger.warning(f"Ensemble models {model_version} not found. Train first.")
            self.model_loaded = False
        else:
            self.model_loaded = True
            logger.info(f"✓ Loaded Ensemble models {model_version}")
            
    def generate_prediction(self, symbol: str) -> Dict:
        """Generate ensemble prediction for a single symbol"""
        if not self.model_loaded:
            return None
            
        try:
            # Get features
            features = DataProcessor.prepare_features(symbol, days=365) # Need long history for metrics
            
            if features.empty or len(features) < 30:
                return None
            
            # Get Prediction
            pred = self.ensemble.predict(features)
            
            return {
                'symbol': symbol,
                'trend_class': pred['trend_class'],
                'confidence': pred['confidence'],
                'model_votes': pred['model_votes'],
                'model_confidences': pred['model_confidences'],
                'class_probabilities': pred['class_probabilities'],
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error predicting {symbol}: {e}")
            return None

    def generate_batch_predictions(self, symbols: List[str]) -> List[Dict]:
        """Generate predictions for multiple symbols"""
        logger.info(f"Generating Ensemble predictions for {len(symbols)} symbols...")
        predictions = []
        
        for i, symbol in enumerate(symbols, 1):
            if i % 10 == 0:
                logger.info(f"  Progress: {i}/{len(symbols)}")
                
            pred = self.generate_prediction(symbol)
            if pred:
                predictions.append(pred)
                logger.info(f"  {symbol}: {pred['trend_class']} ({pred['confidence']}%)")
                
        return predictions

    def save_predictions_to_db(self, predictions: List[Dict]):
        """Save predictions to ml_predictions table"""
        query = """
            INSERT INTO ml_predictions 
            (symbol, prediction_type, prediction_value, confidence, 
             model_version, created_at, metadata)
            VALUES (%s, %s, %s, %s, %s, NOW(), %s)
            ON DUPLICATE KEY UPDATE
                prediction_value = VALUES(prediction_value),
                confidence = VALUES(confidence),
                model_version = VALUES(model_version),
                metadata = VALUES(metadata),
                created_at = NOW()
        """
        
        values = []
        for pred in predictions:
            metadata = json.dumps({
                'model_votes': pred['model_votes'],
                'model_confidences': pred['model_confidences'],
                'class_probabilities': pred['class_probabilities'],
                'timestamp': pred['timestamp']
            })
            
            values.append((
                pred['symbol'],
                'ensemble', # Distinct type
                pred['trend_class'],
                pred['confidence'],
                self.model_version,
                metadata
            ))
            
        if values:
            db.execute_many(query, values)
            logger.info(f"✓ Saved {len(values)} ensemble predictions to database")


def run_ensemble_predictions():
    """Run daily ensemble generation"""
    generator = EnsemblePredictionGenerator()
    
    # Get active symbols
    symbols = get_top_symbols(100) # Broad coverage for ensemble
    
    predictions = generator.generate_batch_predictions(symbols)
    generator.save_predictions_to_db(predictions)


if __name__ == "__main__":
    run_ensemble_predictions()
