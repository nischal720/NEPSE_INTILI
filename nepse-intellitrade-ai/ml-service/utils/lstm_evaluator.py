"""
Evaluation utilities for two-stage LSTM
Trading-focused metrics
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from sklearn.metrics import confusion_matrix, classification_report
import logging

logger = logging.getLogger(__name__)


class LSTMEvaluator:
    """Evaluate two-stage LSTM with trading-focused metrics"""
    
    @staticmethod
    def evaluate_predictions(y_true_move: np.ndarray,
                            y_true_direction: np.ndarray,
                            predictions: List[Dict]) -> Dict:
        """
        Evaluate predictions with trading-focused metrics
        
        Args:
            y_true_move: True move labels (1=MOVE, 0=NO-MOVE)
            y_true_direction: True direction labels (1=UP, 0=DOWN)
            predictions: List of prediction dictionaries from ConfidencePredictor
            
        Returns:
            Dictionary with comprehensive metrics
        """
        total = len(predictions)
        
        # Filter to tradable signals only
        tradable_mask = [p['trade'] for p in predictions]
        tradable_indices = [i for i, trade in enumerate(tradable_mask) if trade]
        
        n_tradable = sum(tradable_mask)
        coverage = n_tradable / total * 100 if total > 0 else 0
        
        if n_tradable == 0:
            return {
                'error': 'No tradable signals',
                'coverage': 0.0,
                'total_signals': total
            }
        
        # Extract predictions for tradable signals
        pred_directions = np.array([
            1 if predictions[i]['direction'] == 'UP' else 0
            for i in tradable_indices
        ])
        true_directions = y_true_direction[tradable_indices]
        
        # Calculate accuracy
        correct = (pred_directions == true_directions).sum()
        filtered_accuracy = correct / n_tradable * 100
        
        # Precision by direction
        up_pred_mask = pred_directions == 1
        down_pred_mask = pred_directions == 0
        
        precision_up = 0.0
        precision_down = 0.0
        
        if up_pred_mask.sum() > 0:
            precision_up = (pred_directions[up_pred_mask] == true_directions[up_pred_mask]).sum() / up_pred_mask.sum() * 100
        
        if down_pred_mask.sum() > 0:
            precision_down = (pred_directions[down_pred_mask] == true_directions[down_pred_mask]).sum() / down_pred_mask.sum() * 100
        
        # Recall by direction
        true_up_mask = true_directions == 1
        true_down_mask = true_directions == 0
        
        recall_up = 0.0
        recall_down = 0.0
        
        if true_up_mask.sum() > 0:
            recall_up = (pred_directions[true_up_mask] == 1).sum() / true_up_mask.sum() * 100
        
        if true_down_mask.sum() > 0:
            recall_down = (pred_directions[true_down_mask] == 0).sum() / true_down_mask.sum() * 100
        
        # Average confidence
        confidences = [predictions[i]['combined_confidence'] for i in tradable_indices]
        avg_confidence = np.mean(confidences)
        
        # Move detection accuracy (on all samples)
        pred_moves = np.array([1 if p['move_confidence'] > 50 else 0 for p in predictions])
        move_accuracy = (pred_moves == y_true_move).sum() / total * 100
        
        return {
            'total_days': total,
            'tradable_signals': n_tradable,
            'coverage': round(coverage, 2),
            
            # Main metric: accuracy on tradable signals
            'filtered_accuracy': round(filtered_accuracy, 2),
            
            # By direction
            'up_predictions': int(up_pred_mask.sum()),
            'down_predictions': int(down_pred_mask.sum()),
            'precision_up': round(precision_up, 2),
            'precision_down': round(precision_down, 2),
            'recall_up': round(recall_up, 2),
            'recall_down': round(recall_down, 2),
            
            # Confidence
            'avg_confidence': round(avg_confidence, 2),
            'min_confidence': round(min(confidences), 2) if confidences else 0,
            'max_confidence': round(max(confidences), 2) if confidences else 0,
            
            # Move detection
            'move_detection_accuracy': round(move_accuracy, 2),
            
            # Correct/incorrect
            'correct_predictions': int(correct),
            'incorrect_predictions': int(n_tradable - correct)
        }
    
    @staticmethod
    def create_confusion_matrices(y_true_move: np.ndarray,
                                  y_true_direction: np.ndarray,
                                  predictions: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create confusion matrices for both stages
        
        Returns:
            Tuple of (move_cm, direction_cm)
        """
        # Stage 1: Move detection
        pred_moves = np.array([1 if p['move_confidence'] > 50 else 0 for p in predictions])
        move_cm = confusion_matrix(y_true_move, pred_moves)
        
        # Stage 2: Direction (only on tradable signals)
        tradable_indices = [i for i, p in enumerate(predictions) if p['trade']]
        
        if len(tradable_indices) > 0:
            pred_directions = np.array([
                1 if predictions[i]['direction'] == 'UP' else 0
                for i in tradable_indices
            ])
            true_directions = y_true_direction[tradable_indices]
            direction_cm = confusion_matrix(true_directions, pred_directions)
        else:
            direction_cm = np.array([[0, 0], [0, 0]])
        
        return move_cm, direction_cm
    
    @staticmethod
    def generate_report(y_true_move: np.ndarray,
                       y_true_direction: np.ndarray,
                       predictions: List[Dict],
                       symbol: str = None) -> str:
        """
        Generate comprehensive evaluation report
        
        Args:
            y_true_move: True move labels
            y_true_direction: True direction labels
            predictions: Predictions from ConfidencePredictor
            symbol: Optional symbol name
            
        Returns:
            Formatted report string
        """
        metrics = LSTMEvaluator.evaluate_predictions(
            y_true_move, y_true_direction, predictions
        )
        
        move_cm, direction_cm = LSTMEvaluator.create_confusion_matrices(
            y_true_move, y_true_direction, predictions
        )
        
        title = "Two-Stage LSTM Evaluation Report"
        if symbol:
            title += f" - {symbol}"
        
        report = f"""
{'=' * 70}
{title}
{'=' * 70}

COVERAGE METRICS
{'-' * 70}
Total Days:              {metrics['total_days']}
Tradable Signals:        {metrics['tradable_signals']} ({metrics['coverage']:.1f}%)
No-Trade Decisions:      {metrics['total_days'] - metrics['tradable_signals']} ({100-metrics['coverage']:.1f}%)

ACCURACY METRICS (Tradable Signals Only)
{'-' * 70}
Filtered Accuracy:       {metrics['filtered_accuracy']:.2f}% ⭐ TARGET: >70%
Correct Predictions:     {metrics['correct_predictions']}
Incorrect Predictions:   {metrics['incorrect_predictions']}

DIRECTION BREAKDOWN
{'-' * 70}
UP Predictions:          {metrics['up_predictions']}
  - Precision (UP):      {metrics['precision_up']:.2f}%
  - Recall (UP):         {metrics['recall_up']:.2f}%

DOWN Predictions:        {metrics['down_predictions']}
  - Precision (DOWN):    {metrics['precision_down']:.2f}%
  - Recall (DOWN):       {metrics['recall_down']:.2f}%

CONFIDENCE ANALYSIS
{'-' * 70}
Average Confidence:      {metrics['avg_confidence']:.2f}%
Min Confidence:          {metrics['min_confidence']:.2f}%
Max Confidence:          {metrics['max_confidence']:.2f}%

MOVE DETECTION (All Samples)
{'-' * 70}
Move Detection Accuracy: {metrics['move_detection_accuracy']:.2f}%

CONFUSION MATRIX - STAGE 1 (Move Detection)
{'-' * 70}
                  Predicted
                NO-MOVE    MOVE
Actual NO-MOVE    {move_cm[0][0]:5d}   {move_cm[0][1]:5d}
       MOVE       {move_cm[1][0]:5d}   {move_cm[1][1]:5d}

CONFUSION MATRIX - STAGE 2 (Direction, on tradable only)
{'-' * 70}
                  Predicted
                 DOWN      UP
Actual DOWN      {direction_cm[0][0]:5d}   {direction_cm[0][1]:5d}
       UP        {direction_cm[1][0]:5d}   {direction_cm[1][1]:5d}

PERFORMANCE ASSESSMENT
{'-' * 70}
"""
        
        # Assessment
        if metrics['filtered_accuracy'] >= 70:
            report += "✓ TARGET ACHIEVED: Filtered accuracy >= 70%\n"
        else:
            report += f"⚠ BELOW TARGET: {70 - metrics['filtered_accuracy']:.1f}% below 70% goal\n"
        
        if 20 <= metrics['coverage'] <= 30:
            report += "✓ GOOD COVERAGE: 20-30% range (quality over quantity)\n"
        elif metrics['coverage'] < 20:
            report += f"⚠ LOW COVERAGE: Consider lowering thresholds\n"
        else:
            report += f"⚠ HIGH COVERAGE: Consider raising thresholds for better accuracy\n"
        
        if metrics['precision_up'] >= 65 and metrics['precision_down'] >= 65:
            report += "✓ BALANCED PRECISION: Both directions > 65%\n"
        else:
            report += "⚠ IMBALANCED: Check for directional bias\n"
        
        report += "\n" + "=" * 70 + "\n"
        
        return report
    
    @staticmethod
    def plot_accuracy_vs_coverage(y_true_move: np.ndarray,
                                  y_true_direction: np.ndarray,
                                  move_probs: np.ndarray,
                                  direction_probs: np.ndarray) -> pd.DataFrame:
        """
        Generate accuracy vs coverage curve data
        
        Returns:
            DataFrame with threshold, accuracy, coverage
        """
        from models.confidence_predictor import ConfidencePredictor
        
        results = []
        
        for move_thresh in np.arange(0.50, 0.85, 0.05):
            for dir_thresh in np.arange(0.50, 0.85, 0.05):
                predictor = ConfidencePredictor(
                    move_threshold=move_thresh,
                    direction_threshold=dir_thresh
                )
                
                predictions = predictor.predict_batch(move_probs, direction_probs)
                metrics = LSTMEvaluator.evaluate_predictions(
                    y_true_move, y_true_direction, predictions
                )
                
                if 'error' not in metrics:
                    results.append({
                        'move_threshold': move_thresh,
                        'direction_threshold': dir_thresh,
                        'accuracy': metrics['filtered_accuracy'],
                        'coverage': metrics['coverage'],
                        'tradable_signals': metrics['tradable_signals']
                    })
        
        return pd.DataFrame(results)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage with mock data
    np.random.seed(42)
    
    n_samples = 100
    y_true_move = np.random.choice([0, 1], n_samples, p=[0.7, 0.3])
    y_true_direction = np.random.choice([0, 1], n_samples)
    
    # Mock predictions
    from models.confidence_predictor import ConfidencePredictor
    
    predictor = ConfidencePredictor(move_threshold=0.65, direction_threshold=0.60)
    move_probs = np.random.uniform(0.3, 0.9, n_samples)
    direction_probs = np.random.uniform(0.2, 0.8, n_samples)
    predictions = predictor.predict_batch(move_probs, direction_probs)
    
    # Generate report
    report = LSTMEvaluator.generate_report(
        y_true_move, y_true_direction, predictions, symbol="TEST"
    )
    print(report)
