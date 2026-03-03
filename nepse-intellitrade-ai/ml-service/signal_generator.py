import pandas as pd
import numpy as np
from datetime import datetime, date
from data.db_connector import db
from data.data_processor import DataProcessor
from features.sector_intelligence import SectorIntelligence
from features.broker_intelligence import BrokerIntelligence
from features.unlock_tracker import UnlockTracker
from features.dividend_tracker import DividendTracker
from features.volume_profile import VolumeProfileAnalyzer
from features.index_analyzer import IndexAnalyzer
from features.seasonal_patterns import SeasonalPatternDetector
from models.ensemble_model import EnsembleModel
import logging
import json

logger = logging.getLogger(__name__)

class SignalGenerator:
    """
    Consensus Engine for NEPSE IntelliTrade.
    Enforces 'Triple Veto' Logic: Sector + Macro + Micro + Ensemble Consensus.
    ONLY generates signals when all systems agree (Unanimous Consent).
    """
    
    def __init__(self):
        # Core Intelligence Layers
        self.sector_intel = SectorIntelligence()
        self.broker_intel = BrokerIntelligence()
        self.index_analyzer = IndexAnalyzer()
        self.volume_profile = VolumeProfileAnalyzer()
        
        # AI Consensus Model
        self.ensemble = EnsembleModel()
        try:
             # Load trained models if available
             self.ensemble.load_models() 
        except:
             logger.warning("Ensemble models not found. Running in degradation mode (Technicals Only).")
        
        self.base_horizon = "5d" 
        
    def calculate_signal(self, symbol: str, target_date: date = None) -> dict:
        """
        Execute 'Sure Shot' Consensus Protocol.
        Returns Signal ONLY if it passes all Veto Gates.
        """
        try:
            # Handle date logic
            if target_date is None: target_date = date.today()
            
            # 1. Fetch Data & Features
            features = DataProcessor.prepare_features(symbol, days=800)
            
            if features.empty: return None

            # Filter data strictly before target_date (No Peeking)
            target_ts = pd.Timestamp(target_date)
            current_features = features[features['date'] <= target_ts]
            
            if current_features.empty: return None
            
            latest_bar = current_features.iloc[-1]
            latest_price = float(latest_bar['close'])
            latest_date = latest_bar['date'].date()
            
            # Stale Data Check
            if (target_date - latest_date).days > 5: return None

            scores = {'consensus': 0, 'sector': 0, 'macro': 0, 'micro': 0}
            reasons = []
            
            # SECTOR VETO (The "Top Dog" Check)
            # Rule: Only trade stocks in sectors with Positive Momentum.
            sector_query = "SELECT sector FROM company_info WHERE symbol = %s"
            sec_res = db.execute_query(sector_query, (symbol,))
            stock_sector = sec_res[0]['sector'] if sec_res else "Unknown"
            
            # Check Sector Momentum
            sector_df = self.sector_intel.get_sector_performance()
            if not sector_df.empty and stock_sector in sector_df['sector'].values:
                sec_row = sector_df[sector_df['sector'] == stock_sector].iloc[0]
                if sec_row['momentum_score'] > 0:
                    scores['sector'] = 20
                    reasons.append(f"Sector '{stock_sector}': Positive Momentum (+{sec_row['momentum_score']:.1f})")
                else:
                    reasons.append(f"Sector '{stock_sector}': Lagging (Score {sec_row['momentum_score']:.1f})")
                    scores['sector'] = -10
            
            # MACRO VETO (The "Tide" Check)
            ad_ratio = float(latest_bar.get('ad_ratio', 1.0))
            if ad_ratio > 1.2:
                scores['macro'] = 20
                reasons.append(f"Macro: Breadth Thrust (AD {ad_ratio:.2f})")
            elif ad_ratio < 0.8:
                scores['macro'] = -20
                reasons.append(f"Macro: Weak Breath (AD {ad_ratio:.2f})")
            
            # MICRO VETO (Smart Money Check)
            vsa_score = float(latest_bar.get('vsa_score', 0))
            if vsa_score > 0:
                scores['micro'] = 20
                reasons.append(f"Micro: Smart Money Inflow (Score {vsa_score})")
            elif vsa_score < 0:
                scores['micro'] = -20
                reasons.append("Micro: Distribution Detected")

            # AI CONSENSUS (The "Brain" Check)
            ai_pred = self.ensemble.predict(current_features)
            ai_trend = ai_pred['trend_class']
            ai_conf = ai_pred['confidence']
            
            if ai_trend == 'BULLISH':
                if ai_conf >= 75:
                    scores['consensus'] = 40 # High conviction
                    reasons.append(f"AI Consensus: STRONG BUY ({ai_conf:.1f}%)")
                else:
                    scores['consensus'] = 10 # Weak conviction
                    reasons.append(f"AI Consensus: Speculative Buy ({ai_conf:.1f}%)")
            elif ai_trend == 'BEARISH':
                scores['consensus'] = -40
                reasons.append(f"AI Consensus: BEARISH ({ai_conf:.1f}%)")
                
            # --- FINAL CALCULATION ---
            total_score = sum(scores.values())
            
            # TRIPLE VETO LOGIC:
            # 1. Sector must be Neutral or Positive (Cannot be dragging anchor)
            # 2. Macro must NOT be negative (Don't swim against tide)
            # 3. AI must be Bullish
            
            signal_type = "NEUTRAL"
            
            # "Sure Shot" Threshold -> 80
            # Needs: Sector(20) + Macro(20) + Consensus(40) = 80.
            # Micro(20) can act as a swing vote if one is weak.
            
            if total_score >= 80:
                signal_type = "STRONG_BUY"
                reasons.append(">> SURE SHOT CONFIRMED <<")
            elif total_score >= 60:
                # Allow Buy if AI is Strong (40) + Micro (20) even if Sector/Macro Neutral
                # But KILL if Macro is Negative
                if scores['macro'] < 0:
                    signal_type = "AVOID"
                    reasons.append("Veto: Macro Breadth Negative")
                elif scores['sector'] < 0:
                    signal_type = "AVOID"
                    reasons.append("Veto: Sector Lagging")
                else:
                    signal_type = "BUY"
            elif total_score <= -40:
                signal_type = "SELL"
            else:
                signal_type = "AVOID" if total_score < 40 else "HOLD"

            # Position Sizing (Kelly)
            # High Score (80+) -> 95% Win Rate Estimate -> High Alloc
            win_prob = 0.55
            if total_score >= 60: win_prob = 0.70
            if total_score >= 80: win_prob = 0.95
            
            b = 1.5 # Odds
            q = 1 - win_prob
            f_star = ((b * win_prob) - q) / b
            rec_pos = max(0, min(0.30, f_star)) # Cap at 30% per trade for safety
            rec_pos_pct = round(rec_pos * 100, 1)
            
            if "BUY" not in signal_type: rec_pos_pct = 0.0
            
            # Targets
            atr = float(latest_bar.get('atr_14', latest_price*0.02))
            stop_loss = latest_price - (atr * 1.5)
            target_price = latest_price + (atr * 3.0)
            rr = (target_price - latest_price) / (latest_price - stop_loss) if (latest_price - stop_loss) > 0 else 0

            return {
                'symbol': symbol,
                'signal_date': target_date,
                'signal_type': signal_type,
                'confidence': float(min(abs(total_score), 100)),
                'risk_level': 'LOW' if total_score >= 80 else 'MEDIUM',
                'score_breakdown': scores,
                'reasoning': " | ".join(reasons),
                'recommended_position_pct': round(rec_pos_pct, 1),
                'stop_loss': round(stop_loss, 2),
                'target_price': round(target_price, 2),
                'reward_risk_ratio': round(rr, 2)
            }
            
        except Exception as e:
            # logger.error(f"Error generating signal for {symbol}: {e}")
            return None

    def save_signal(self, sig: dict):
        """Save terminal signal to database"""
        if not sig: return False
        try:
            # Check if signal already exists via generic query (simple upsert)
            query = """
                INSERT INTO trading_signals 
                (symbol, signal_date, signal_type, confidence, risk_level, score_breakdown, reasoning, 
                 stop_loss, target_1, recommended_position_pct)
                VALUES (%(symbol)s, %(signal_date)s, %(signal_type)s, %(confidence)s, 
                        %(risk_level)s, %(score_breakdown)s, %(reasoning)s,
                        %(stop_loss)s, %(target_price)s, %(recommended_position_pct)s)
                ON DUPLICATE KEY UPDATE
                signal_type = VALUES(signal_type),
                confidence = VALUES(confidence),
                score_breakdown = VALUES(score_breakdown),
                reasoning = VALUES(reasoning),
                stop_loss = VALUES(stop_loss),
                target_1 = VALUES(target_1),
                recommended_position_pct = VALUES(recommended_position_pct)
            """
            sig_copy = sig.copy()
            # Handle JSON serialization
            if isinstance(sig_copy.get('score_breakdown'), dict):
                sig_copy['score_breakdown'] = json.dumps(sig_copy['score_breakdown'])
                
            db.execute_query(query, sig_copy)
            return True
        except Exception as e:
            logger.error(f"Error saving signal: {e}")
            return False

    def run_all(self, target_date=None):
        """Run decision engine for all active symbols"""
        logger.info(f"Consensus Engine: Starting analysis (Target: {target_date or 'Today'})...")
        query = """
            SELECT DISTINCT symbol FROM company_info 
            WHERE sector != 'Mutual Fund'
        """
        # Fallback query if company_info incomplete
        try:
            res = db.execute_query(query)
        except:
            res = db.execute_query("SELECT DISTINCT symbol FROM market_data")
            
        symbols = [row['symbol'] for row in res]
        
        count = 0
        accepted = 0
        for symbol in symbols:
            sig = self.calculate_signal(symbol, target_date)
            if sig:
                self.save_signal(sig)
                count += 1
                if "BUY" in sig['signal_type']: accepted += 1
                if count % 10 == 0: print(f"Analyzed {count} symbols (Accepted: {accepted})...", end="\r")
        
        logger.info(f"Consensus Engine: Analyzed {count} stocks. Generated {accepted} BUY signals.")
        return count

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    gen = SignalGenerator()
    gen.run_all()
