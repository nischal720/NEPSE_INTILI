"""
DEPRECATED: This file is deprecated in favor of two_stage_lstm.py

The original price_predictor_lstm.py has been replaced by the new two-stage LSTM system.

For the new implementation, see:
- models/two_stage_lstm.py - Main two-stage LSTM architecture
- models/lstm_predictor.py - Alternative LSTM implementation (if still in use)

To use the new two-stage LSTM:

    from models.two_stage_lstm import TwoStageLSTM
    
    lstm = TwoStageLSTM(
        sequence_length=30,
        atr_period=14,
        lookforward=5,
        atr_multiplier=1.5
    )
    
    # Train
    X_train, y_train, X_val, y_val = lstm.prepare_training_data(symbols)
    lstm.train(X_train, y_train, X_val, y_val)
    lstm.save_model()
    
    # Predict
    prediction = lstm.predict(features)

This file is kept for backward compatibility but contains no implementation.
"""

# Legacy compatibility class (empty implementation)
class PricePredictorLSTM:
    """
    DEPRECATED: Use TwoStageLSTM instead
    
    This class is kept for backward compatibility with train_lstm.py
    but has no actual implementation.
    """
    
    def __init__(self):
        raise DeprecationWarning(
            "PricePredictorLSTM is deprecated. Use TwoStageLSTM instead:\n"
            "from models.two_stage_lstm import TwoStageLSTM"
        )
    
    def train(self, *args, **kwargs):
        raise NotImplementedError("Use TwoStageLSTM instead")
    
    def predict(self, *args, **kwargs):
        raise NotImplementedError("Use TwoStageLSTM instead")
    
    def save_model(self, *args, **kwargs):
        raise NotImplementedError("Use TwoStageLSTM instead")
