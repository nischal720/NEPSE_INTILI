"""
Training script for Two-Stage LSTM
Includes proper validation and model saving
"""

import logging
import argparse
from typing import List
import os

from models.two_stage_lstm import TwoStageLSTM
from utils.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_top_symbols(limit: int = 30) -> List[str]:
    """Get top symbols by trading volume"""
    from data.db_connector import db
    
    query = """
        SELECT ci.symbol
        FROM company_info ci
        JOIN market_data md ON ci.symbol = md.symbol
        WHERE ci.sector NOT IN ('Mutual Fund', 'Promoter Share')
        GROUP BY ci.symbol
        HAVING COUNT(DISTINCT md.date) > 200
        ORDER BY SUM(md.volume * md.close) DESC
        LIMIT %s
    """
    
    results = db.execute_query(query, (limit,))
    symbols = [row['symbol'] for row in results]
    
    logger.info(f"Selected {len(symbols)} top symbols for training")
    return symbols


def train_two_stage_lstm(
    symbols: List[str] = None,
    sequence_length: int = 30,
    atr_period: int = 14,
    lookforward: int = 5,
    atr_multiplier: float = 1.5,
    lookback_days: int = 500,
    epochs: int = 50,
    batch_size: int = 32,
    model_version: str = "v2.0",
    use_class_weights: bool = True
):
    """
    Train two-stage LSTM model
    
    Args:
        symbols: List of symbols (if None, auto-select top 30)
        sequence_length: LSTM sequence length
        atr_period: ATR calculation period
        lookforward: Prediction horizon
        atr_multiplier: ATR threshold multiplier
        lookback_days: Historical data per symbol
        epochs: Training epochs
        batch_size: Batch size
        model_version: Model version identifier
    """
    
    logger.info("=" * 60)
    logger.info("Two-Stage LSTM Training Pipeline")
    logger.info("=" * 60)
    
    # Get symbols
    if symbols is None:
        symbols = get_top_symbols(30)
    
    logger.info(f"Using {len(symbols)} symbols: {', '.join(symbols[:10])}...")
    
    # Initialize model
    lstm = TwoStageLSTM(
        sequence_length=sequence_length,
        atr_period=atr_period,
        lookforward=lookforward,
        atr_multiplier=atr_multiplier,
        model_version=model_version
    )
    
    logger.info(f"Model Configuration:")
    logger.info(f"  - Sequence Length: {sequence_length}")
    logger.info(f"  - ATR Period: {atr_period}")
    logger.info(f"  - Lookforward: {lookforward} days")
    logger.info(f"  - ATR Multiplier: {atr_multiplier}")
    logger.info(f"  - Model Version: {model_version}")
    
    # Prepare data
    logger.info("\n" + "=" * 60)
    logger.info("Preparing Training Data")
    logger.info("=" * 60)
    
    X_train, y_train, X_val, y_val = lstm.prepare_training_data(
        symbols=symbols,
        lookback_days=lookback_days
    )
    
    logger.info(f"\nData shapes:")
    logger.info(f"  X_train: {X_train.shape}")
    logger.info(f"  X_val: {X_val.shape}")
    logger.info(f"  Move labels (train): {y_train['move_detector'].shape}")
    logger.info(f"  Direction labels (train): {y_train['direction'].shape}")
    
    # Train
    logger.info("\n" + "=" * 60)
    logger.info("Training Model")
    logger.info("=" * 60)
    
    history = lstm.train(
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        y_val=y_val,
        epochs=epochs,
        batch_size=batch_size,
        use_class_weights=True
    )
    
    # Save model
    logger.info("\n" + "=" * 60)
    logger.info("Saving Model")
    logger.info("=" * 60)
    
    lstm.save_model()
    
    logger.info(f"\nTraining complete!")
    logger.info(f"Model saved to: {os.path.join(settings.MODEL_PATH, f'two_stage_lstm_{model_version}')}")
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("Training Summary")
    logger.info("=" * 60)
    
    final_epoch = len(history.history['loss'])
    logger.info(f"Epochs trained: {final_epoch}")
    for key, values in history.history.items():
        if key.startswith('val_'):
            logger.info(f"Final {key}: {values[-1]:.4f}")
    
    return lstm, history


    return lstm, history


def run_training_pipeline():
    """Wrapper function for automated pipeline execution"""
    try:
        train_two_stage_lstm(
            symbols=None, # Auto-select
            epochs=50,
            use_class_weights=True
        )
        logger.info("Training pipeline completed successfully")
        return True
    except Exception as e:
        logger.error(f"Training pipeline failed: {e}")
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train Two-Stage LSTM for NEPSE')
    
    parser.add_argument('--symbols', type=str, nargs='+', default=None,
                       help='Specific symbols to train on (default: auto-select top 30)')
    parser.add_argument('--sequence-length', type=int, default=30,
                       help='LSTM sequence length (default: 30)')
    parser.add_argument('--atr-period', type=int, default=14,
                       help='ATR calculation period (default: 14)')
    parser.add_argument('--lookforward', type=int, default=5,
                       help='Prediction horizon in days (default: 5)')
    parser.add_argument('--atr-multiplier', type=float, default=1.5,
                       help='ATR threshold multiplier (default: 1.5)')
    parser.add_argument('--lookback-days', type=int, default=500,
                       help='Historical data per symbol (default: 500)')
    parser.add_argument('--epochs', type=int, default=50,
                       help='Training epochs (default: 50)')
    parser.add_argument('--batch-size', type=int, default=32,
                       help='Batch size (default: 32)')
    parser.add_argument('--model-version', type=str, default='v2.0',
                       help='Model version (default: v2.0)')
    parser.add_argument('--no-class-weights', action='store_true',
                       help='Disable class weights')
    
    args = parser.parse_args()
    
    try:
        train_two_stage_lstm(
            symbols=args.symbols,
            sequence_length=args.sequence_length,
            atr_period=args.atr_period,
            lookforward=args.lookforward,
            atr_multiplier=args.atr_multiplier,
            lookback_days=args.lookback_days,
            epochs=args.epochs,
            batch_size=args.batch_size,
            model_version=args.model_version,
            use_class_weights=not args.no_class_weights
        )
    except Exception as e:
        logger.error(f"Training failed: {e}", exc_info=True)
        raise
