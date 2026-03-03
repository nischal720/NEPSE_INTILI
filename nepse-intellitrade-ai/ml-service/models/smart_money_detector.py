import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from typing import Dict
import logging

logger = logging.getLogger(__name__)

class SmartMoneyDetector:
    """Detect smart money accumulation/distribution using clustering and anomaly detection"""
    
    def __init__(self):
        self.kmeans = KMeans(n_clusters=3, random_state=42)
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
    
    def analyze_floorsheet(self, floorsheet_data: pd.DataFrame) -> Dict:
        """
        Analyze floorsheet data for smart money signals
        
        Args:
            floorsheet_data: DataFrame with columns: buyer_broker, seller_broker, quantity, rate
        
        Returns:
            Dictionary with smart money signal and confidence
        """
        if floorsheet_data.empty:
            return {
                "signal": "NEUTRAL",
                "confidence": 50,
                "accumulation_score": 0,
                "broker_concentration": 0
            }
        
        # Calculate broker metrics
        buyer_volume = floorsheet_data.groupby('buyer_broker')['quantity'].sum().sort_values(ascending=False)
        seller_volume = floorsheet_data.groupby('seller_broker')['quantity'].sum().sort_values(ascending=False)
        
        total_volume = floorsheet_data['quantity'].sum()
        
        # Top 5 buyers and sellers
        top_buyers = buyer_volume.head(5).sum()
        top_sellers = seller_volume.head(5).sum()
        
        # Calculate accumulation score (-100 to +100)
        accumulation_score = ((top_buyers - top_sellers) / total_volume) * 100
        
        # Broker concentration (top 3 brokers' share)
        top_3_volume = max(buyer_volume.head(3).sum(), seller_volume.head(3).sum())
        broker_concentration = (top_3_volume / total_volume) * 100
        
        # Determine signal
        signal = self._classify_signal(accumulation_score, broker_concentration)
        
        # Calculate confidence
        confidence = self._calculate_confidence(accumulation_score, broker_concentration)
        
        return {
            "signal": signal,
            "confidence": round(confidence, 2),
            "accumulation_score": round(accumulation_score, 2),
            "broker_concentration": round(broker_concentration, 2),
            "top_buyer": buyer_volume.index[0] if not buyer_volume.empty else None,
            "top_seller": seller_volume.index[0] if not seller_volume.empty else None
        }
    
    def _classify_signal(self, accumulation_score: float, concentration: float) -> str:
        """Classify smart money signal based on metrics"""
        # High concentration + positive accumulation = ACCUMULATION
        if concentration > 40 and accumulation_score > 15:
            return "ACCUMULATION"
        
        # High concentration + negative accumulation = DISTRIBUTION
        elif concentration > 40 and accumulation_score < -15:
            return "DISTRIBUTION"
        
        # Otherwise neutral
        else:
            return "NEUTRAL"
    
    def _calculate_confidence(self, accumulation_score: float, concentration: float) -> float:
        """Calculate confidence based on signal strength"""
        # Base confidence
        confidence = 50
        
        # Add confidence based on accumulation score magnitude
        confidence += min(abs(accumulation_score) * 0.5, 25)
        
        # Add confidence based on concentration
        confidence += min((concentration - 30) * 0.5, 25) if concentration > 30 else 0
        
        return min(100, max(0, confidence))
    
    def detect_operator_entry(self, floorsheet_intelligence: pd.DataFrame) -> Dict:
        """
        Detect sudden operator entry using anomaly detection
        
        Args:
            floorsheet_intelligence: Historical floorsheet intelligence DataFrame
        
        Returns:
            Dictionary with operator entry signal
        """
        if len(floorsheet_intelligence) < 10:
            return {"operator_detected": False, "anomaly_score": 0}
        
        # Feature: broker concentration
        X = floorsheet_intelligence[['broker_concentration', 'accumulation_score']].values
        
        # Detect anomalies
        predictions = self.isolation_forest.fit_predict(X)
        anomaly_scores = self.isolation_forest.score_samples(X)
        
        # Check latest data point
        latest_prediction = predictions[-1]
        latest_anomaly_score = anomaly_scores[-1]
        
        operator_detected = latest_prediction == -1  # -1 indicates anomaly
        
        return {
            "operator_detected": bool(operator_detected),
            "anomaly_score": round(float(latest_anomaly_score), 4),
            "concentration": float(floorsheet_intelligence['broker_concentration'].iloc[-1])
        }
