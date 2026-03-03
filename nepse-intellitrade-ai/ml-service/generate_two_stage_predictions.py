"""
Unified prediction generator using Two-Stage LSTM
Generates high-confidence tradable signals for NEPSE
"""

import logging
from typing import Dict, List
from datetime import datetime

from models.two_stage_lstm import TwoStageLSTM
from models.confidence_predictor import ConfidencePredictor
from data.data_processor import DataProcessor
from data.db_connector import db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TwoStagePredictionGenerator:
    """
    Generate tradable predictions using two-stage LSTM
    """
    
    def __init__(self,
                 model_version: str = "v2.0",
                 move_threshold: float = 0.70,
                 direction_threshold: float = 0.65):
        """
        Args:
            model_version: Model version to load
            move_threshold: Confidence threshold for move detection
            direction_threshold: Confidence threshold for direction
        """
        self.model_version = model_version
        self.lstm = TwoStageLSTM(model_version=model_version)
        self.confidence_predictor = ConfidencePredictor(
            move_threshold=move_threshold,
            direction_threshold=direction_threshold
        )
        
        # Load model
        if not self.lstm.load_model():
            logger.warning(f"Model {model_version} not found. Train first with train_two_stage_lstm.py")
            self.model_loaded = False
        else:
            self.model_loaded = True
            logger.info(f"✓ Loaded two-stage LSTM model {model_version}")
    
    def generate_prediction(self, symbol: str) -> Dict:
        """
        Generate prediction for a single symbol
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Dictionary with prediction and metadata
        """
        if not self.model_loaded:
            return {
                'symbol': symbol,
                'tradable': False,
                'error': 'Model not loaded',
                'timestamp': datetime.now().isoformat()
            }
        
        try:
            # Get features
            features = DataProcessor.prepare_features(symbol, days=60)
            
            if features.empty or len(features) < self.lstm.sequence_length:
                return {
                    'symbol': symbol,
                    'tradable': False,
                    'error': 'Insufficient data',
                    'timestamp': datetime.now().isoformat()
                }
            
            # Get LSTM prediction
            lstm_pred = self.lstm.predict(features)
            
            # Apply confidence gating
            gated_pred = self.confidence_predictor.predict(
                lstm_pred['move_probability'],
                lstm_pred['direction_probability'],
                return_details=True
            )
            
            # Combine results
            result = {
                'symbol': symbol,
                'tradable': gated_pred['trade'],
                'decision': gated_pred['decision'],
                'direction': gated_pred['direction'],
                'reason': gated_pred['reason'],
                
                # Confidence scores
                'move_confidence': gated_pred['move_confidence'],
                'direction_confidence': gated_pred['direction_confidence'],
                'combined_confidence': gated_pred['combined_confidence'],
                
                # Raw probabilities
                'move_probability': lstm_pred['move_probability'],
                'direction_probability': lstm_pred['direction_probability'],
                
                # Metadata
                'model_version': self.model_version,
                'timestamp': datetime.now().isoformat(),
                'lookforward_days': self.lstm.lookforward,
                'atr_multiplier': self.lstm.atr_multiplier
            }
            
            # Add current price for reference
            if not features.empty:
                result['current_price'] = float(features['close'].iloc[-1])
                result['current_volume'] = float(features['volume'].iloc[-1])
            
            return result
            
        except Exception as e:
            logger.error(f"Error generating prediction for {symbol}: {e}")
            return {
                'symbol': symbol,
                'tradable': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def generate_batch_predictions(self, symbols: List[str]) -> List[Dict]:
        """
        Generate predictions for multiple symbols
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            List of prediction dictionaries
        """
        logger.info(f"Generating predictions for {len(symbols)} symbols...")
        
        predictions = []
        tradable_count = 0
        
        for i, symbol in enumerate(symbols, 1):
            if i % 10 == 0:
                logger.info(f"  Progress: {i}/{len(symbols)}")
            
            pred = self.generate_prediction(symbol)
            predictions.append(pred)
            
            if pred.get('tradable', False):
                tradable_count += 1
                logger.info(f"  ⭐ {symbol}: {pred['decision']} (confidence: {pred['combined_confidence']:.1f}%)")
        
        logger.info(f"✓ Generated {len(predictions)} predictions, {tradable_count} tradable signals")
        
        return predictions
    
    def save_predictions_to_db(self, predictions: List[Dict]):
        """
        Save predictions to ml_predictions table
        
        Args:
            predictions: List of prediction dictionaries
        """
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
        
        import json
        values = []
        
        for pred in predictions:
            # Only save tradable signals or store as NEUTRAL
            if pred.get('tradable', False):
                prediction_value = pred['direction']  # UP or DOWN
                confidence = pred['combined_confidence']
            else:
                prediction_value = 'NEUTRAL'
                confidence = 50.0
            
            metadata = json.dumps({
                'move_confidence': pred.get('move_confidence', 0),
                'direction_confidence': pred.get('direction_confidence', 0),
                'reason': pred.get('reason', ''),
                'lookforward_days': pred.get('lookforward_days', 5),
                'current_price': pred.get('current_price', 0),
                'timestamp': pred.get('timestamp', '')
            })
            
            values.append((
                pred['symbol'],
                'two_stage_lstm',
                prediction_value,
                confidence,
                pred.get('model_version', self.model_version),
                metadata
            ))
        
        if values:
            db.execute_many(query, values)
            logger.info(f"✓ Saved {len(values)} predictions to database")


def run_daily_predictions():
    """
    Run daily prediction generation for top symbols
    """
    logger.info("=" * 70)
    logger.info("Two-Stage LSTM Daily Prediction Generation")
    logger.info("=" * 70)
    
    # Get top symbols
    from train_two_stage_lstm import get_top_symbols
    symbols = get_top_symbols(50)
    
    # Initialize generator
    generator = TwoStagePredictionGenerator(
        model_version="v2.0",
        move_threshold=0.65,
        direction_threshold=0.60
    )
    
    # Generate predictions
    predictions = generator.generate_batch_predictions(symbols)
    
    # Save to database
    generator.save_predictions_to_db(predictions)
    
    # Summary
    tradable = [p for p in predictions if p.get('tradable', False)]
    buy_signals = [p for p in tradable if p['decision'] == 'BUY']
    sell_signals = [p for p in tradable if p['decision'] == 'SELL']
    
    logger.info("\n" + "=" * 70)
    logger.info("PREDICTION SUMMARY")
    logger.info("=" * 70)
    logger.info(f"Total Symbols: {len(predictions)}")
    logger.info(f"Tradable Signals: {len(tradable)} ({len(tradable)/len(predictions)*100:.1f}%)")
    logger.info(f"  - BUY signals: {len(buy_signals)}")
    logger.info(f"  - SELL signals: {len(sell_signals)}")
    logger.info(f"No-Trade Decisions: {len(predictions) - len(tradable)}")
    
    if tradable:
        logger.info(f"\nAvg Confidence: {sum(p['combined_confidence'] for p in tradable)/len(tradable):.1f}%")
        logger.info("\nTop Tradable Signals:")
        sorted_signals = sorted(tradable, key=lambda x: x['combined_confidence'], reverse=True)
        for sig in sorted_signals[:10]:
            logger.info(f"  {sig['symbol']:10s} {sig['decision']:4s} "
                       f"(confidence: {sig['combined_confidence']:5.1f}%, "
                       f"price: {sig.get('current_price', 0):.2f})")
    
    logger.info("=" * 70)


if __name__ == "__main__":
    run_daily_predictions()
