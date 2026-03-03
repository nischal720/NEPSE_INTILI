"""
Confidence-Gated Prediction System
Only generates tradable signals when both stages have high confidence
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class ConfidencePredictor:
    """
    Applies confidence gating to two-stage LSTM predictions
    Only outputs tradable signals when confidence exceeds thresholds
    """
    
    def __init__(self,
                 move_threshold: float = 0.65,
                 direction_threshold: float = 0.60,
                 min_combined_confidence: float = 0.50):
        """
        Args:
            move_threshold: Minimum confidence for move detection (0.5-0.9)
            direction_threshold: Minimum confidence for direction (0.5-0.9)
            min_combined_confidence: Minimum combined confidence score
        """
        self.move_threshold = move_threshold
        self.direction_threshold = direction_threshold
        self.min_combined_confidence = min_combined_confidence
    
    def _calculate_combined_confidence(self, 
                                       move_prob: float, 
                                       direction_prob: float) -> float:
        """
        Calculate combined confidence score
        
        Formula: move_prob * abs(direction_prob - 0.5) * 2
        
        This ensures:
        - High move probability AND
        - Direction far from 50/50 (high certainty)
        
        Returns value between 0 and 1
        """
        # Direction certainty: how far from 0.5 (scaled to 0-1)
        direction_certainty = abs(direction_prob - 0.5) * 2
        
        # Combined score
        combined = move_prob * direction_certainty
        
        return combined
    
    def predict(self, 
                move_prob: float, 
                direction_prob: float,
                return_details: bool = True) -> Dict:
        """
        Apply confidence gating to raw LSTM predictions
        
        Args:
            move_prob: Probability of move (0-1)
            direction_prob: Probability of UP direction (0-1)
            return_details: Return detailed breakdown
            
        Returns:
            Dictionary with gated prediction
        """
        # Gate 1: Check move confidence
        if move_prob < self.move_threshold:
            return {
                'trade': False,
                'decision': 'NO-TRADE',
                'direction': None,
                'reason': 'Low move confidence',
                'move_confidence': round(move_prob * 100, 2),
                'direction_confidence': round(abs(direction_prob - 0.5) * 200, 2),
                'combined_confidence': 0.0
            }
        
        # Gate 2: Check direction confidence (should be far from 0.5)
        direction_certainty = abs(direction_prob - 0.5)
        
        # Convert direction_threshold to certainty threshold
        # If direction_threshold = 0.60, we need prob >= 0.60 or <= 0.40
        # This means certainty >= 0.10 (10% away from 0.5)
        required_certainty = self.direction_threshold - 0.5
        
        if direction_certainty < required_certainty:
            return {
                'trade': False,
                'decision': 'NO-TRADE',
                'direction': None,
                'reason': 'Uncertain direction',
                'move_confidence': round(move_prob * 100, 2),
                'direction_confidence': round(direction_certainty * 200, 2),
                'combined_confidence': 0.0
            }
        
        # Calculate combined confidence
        combined = self._calculate_combined_confidence(move_prob, direction_prob)
        
        # Gate 3: Check combined confidence
        if combined < self.min_combined_confidence:
            return {
                'trade': False,
                'decision': 'NO-TRADE',
                'direction': None,
                'reason': 'Low combined confidence',
                'move_confidence': round(move_prob * 100, 2),
                'direction_confidence': round(direction_certainty * 200, 2),
                'combined_confidence': round(combined * 100, 2)
            }
        
        # All gates passed - TRADABLE SIGNAL
        direction = 'UP' if direction_prob > 0.5 else 'DOWN'
        
        result = {
            'trade': True,
            'decision': f'BUY' if direction == 'UP' else 'SELL',
            'direction': direction,
            'reason': 'High confidence signal',
            'move_confidence': round(move_prob * 100, 2),
            'direction_confidence': round(direction_certainty * 200, 2),
            'combined_confidence': round(combined * 100, 2)
        }
        
        if return_details:
            result['details'] = {
                'move_probability': move_prob,
                'direction_probability': direction_prob,
                'move_threshold': self.move_threshold,
                'direction_threshold': self.direction_threshold,
                'gates_passed': ['move', 'direction', 'combined']
            }
        
        return result
    
    def predict_batch(self, 
                     move_probs: np.ndarray, 
                     direction_probs: np.ndarray) -> List[Dict]:
        """
        Apply confidence gating to batch of predictions
        
        Args:
            move_probs: Array of move probabilities
            direction_probs: Array of direction probabilities
            
        Returns:
            List of prediction dictionaries
        """
        predictions = []
        
        for move_prob, dir_prob in zip(move_probs, direction_probs):
            pred = self.predict(move_prob, dir_prob, return_details=False)
            predictions.append(pred)
        
        return predictions
    
    def get_coverage_stats(self, predictions: List[Dict]) -> Dict:
        """
        Calculate coverage statistics from batch predictions
        
        Args:
            predictions: List of prediction dictionaries
            
        Returns:
            Dictionary with coverage stats
        """
        total = len(predictions)
        tradable = sum(1 for p in predictions if p['trade'])
        
        if total == 0:
            return {
                'total_signals': 0,
                'tradable_signals': 0,
                'coverage': 0.0
            }
        
        # Count by decision
        buy_signals = sum(1 for p in predictions if p.get('decision') == 'BUY')
        sell_signals = sum(1 for p in predictions if p.get('decision') == 'SELL')
        
        # Count by reason
        reasons = {}
        for p in predictions:
            reason = p['reason']
            reasons[reason] = reasons.get(reason, 0) + 1
        
        # Average confidence of tradable signals
        tradable_confidences = [p['combined_confidence'] for p in predictions if p['trade']]
        avg_confidence = np.mean(tradable_confidences) if tradable_confidences else 0.0
        
        return {
            'total_signals': total,
            'tradable_signals': tradable,
            'no_trade_signals': total - tradable,
            'coverage': round(tradable / total * 100, 2),
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'avg_tradable_confidence': round(avg_confidence, 2),
            'rejection_reasons': reasons
        }
    
    def find_optimal_thresholds(self,
                               move_probs: np.ndarray,
                               direction_probs: np.ndarray,
                               y_true: np.ndarray,
                               target_coverage: float = 0.25) -> Tuple[float, float]:
        """
        Find optimal thresholds for target coverage
        
        Args:
            move_probs: Move probabilities
            direction_probs: Direction probabilities
            y_true: True labels (1=UP, 0=DOWN)
            target_coverage: Target coverage percentage (0-1)
            
        Returns:
            Tuple of (optimal_move_threshold, optimal_direction_threshold)
        """
        best_accuracy = 0
        best_move_thresh = 0.65
        best_dir_thresh = 0.60
        
        # Grid search
        for move_thresh in np.arange(0.55, 0.85, 0.05):
            for dir_thresh in np.arange(0.55, 0.85, 0.05):
                # Temporarily set thresholds
                old_move = self.move_threshold
                old_dir = self.direction_threshold
                
                self.move_threshold = move_thresh
                self.direction_threshold = dir_thresh
                
                # Get predictions
                preds = self.predict_batch(move_probs, direction_probs)
                
                # Calculate coverage
                tradable_count = sum(1 for p in preds if p['trade'])
                coverage = tradable_count / len(preds)
                
                # Only consider if coverage is close to target
                if abs(coverage - target_coverage) < 0.05:
                    # Calculate accuracy on tradable signals
                    tradable_preds = [
                        1 if p.get('direction') == 'UP' else 0
                        for i, p in enumerate(preds) if p['trade']
                    ]
                    tradable_true = [
                        y_true[i]
                        for i, p in enumerate(preds) if p['trade']
                    ]
                    
                    if len(tradable_preds) > 0:
                        accuracy = np.mean(np.array(tradable_preds) == np.array(tradable_true))
                        
                        if accuracy > best_accuracy:
                            best_accuracy = accuracy
                            best_move_thresh = move_thresh
                            best_dir_thresh = dir_thresh
                
                # Restore thresholds
                self.move_threshold = old_move
                self.direction_threshold = old_dir
        
        logger.info(f"Optimal thresholds found: move={best_move_thresh:.2f}, "
                   f"direction={best_dir_thresh:.2f}, accuracy={best_accuracy:.4f}")
        
        return best_move_thresh, best_dir_thresh
    
    def visualize_threshold_impact(self, 
                                   move_probs: np.ndarray,
                                   direction_probs: np.ndarray,
                                   y_true: np.ndarray) -> str:
        """
        Create text visualization of how thresholds impact results
        
        Args:
            move_probs: Move probabilities
            direction_probs: Direction probabilities
            y_true: True labels
            
        Returns:
            String with visualization
        """
        results = []
        
        for move_thresh in [0.55, 0.60, 0.65, 0.70, 0.75]:
            for dir_thresh in [0.55, 0.60, 0.65, 0.70]:
                old_move = self.move_threshold
                old_dir = self.direction_threshold
                
                self.move_threshold = move_thresh
                self.direction_threshold = dir_thresh
                
                preds = self.predict_batch(move_probs, direction_probs)
                stats = self.get_coverage_stats(preds)
                
                # Calculate accuracy on tradable
                tradable_preds = [
                    1 if p.get('direction') == 'UP' else 0
                    for i, p in enumerate(preds) if p['trade']
                ]
                tradable_true = [
                    y_true[i]
                    for i, p in enumerate(preds) if p['trade']
                ]
                
                accuracy = 0.0
                if len(tradable_preds) > 0:
                    accuracy = np.mean(np.array(tradable_preds) == np.array(tradable_true)) * 100
                
                results.append({
                    'move': move_thresh,
                    'dir': dir_thresh,
                    'coverage': stats['coverage'],
                    'accuracy': accuracy
                })
                
                self.move_threshold = old_move
                self.direction_threshold = old_dir
        
        # Create visualization
        viz = "\nThreshold Impact Analysis\n"
        viz += "=" * 60 + "\n"
        viz += f"{'Move':>6} {'Dir':>6} {'Coverage':>10} {'Accuracy':>10}\n"
        viz += "-" * 60 + "\n"
        
        for r in results:
            viz += f"{r['move']:>6.2f} {r['dir']:>6.2f} {r['coverage']:>9.1f}% {r['accuracy']:>9.1f}%\n"
        
        return viz


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Example usage
    predictor = ConfidencePredictor(
        move_threshold=0.65,
        direction_threshold=0.60
    )
    
    # Test single prediction
    result = predictor.predict(move_prob=0.75, direction_prob=0.85)
    print("Single Prediction:")
    print(f"  Trade: {result['trade']}")
    print(f"  Decision: {result['decision']}")
    print(f"  Direction: {result['direction']}")
    print(f"  Combined Confidence: {result['combined_confidence']}%")
    
    # Test batch
    np.random.seed(42)
    move_probs = np.random.uniform(0.3, 0.9, 100)
    direction_probs = np.random.uniform(0.2, 0.8, 100)
    
    predictions = predictor.predict_batch(move_probs, direction_probs)
    stats = predictor.get_coverage_stats(predictions)
    
    print(f"\nBatch Predictions (n=100):")
    print(f"  Tradable Signals: {stats['tradable_signals']}")
    print(f"  Coverage: {stats['coverage']}%")
    print(f"  Buy Signals: {stats['buy_signals']}")
    print(f"  Sell Signals: {stats['sell_signals']}")
