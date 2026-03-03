from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging

from models.trend_classifier import TrendClassifier
from models.ensemble_model import EnsembleModel
from models.price_range_projector import PriceRangeProjector
from models.smart_money_detector import SmartMoneyDetector
from data.data_processor import DataProcessor

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize models
ensemble_model = EnsembleModel()
price_projector = PriceRangeProjector()
smart_money = SmartMoneyDetector()

# Request/Response models
class PredictionRequest(BaseModel):
    symbol: str

class TrendPredictionResponse(BaseModel):
    symbol: str
    trend_class: str
    confidence: float
    probabilities: dict

class PriceRangeResponse(BaseModel):
    symbol: str
    ranges: dict

class SmartMoneyResponse(BaseModel):
    symbol: str
    signal: str
    confidence: float
    accumulation_score: float
    broker_concentration: float

# Load model on startup
try:
    ensemble_model.load_models()
    logger.info("Ensemble models loaded successfully")
except Exception as e:
    logger.warning(f"Could not load ensemble models: {e}")

@router.post("/predict/trend", response_model=TrendPredictionResponse)
async def predict_trend(request: PredictionRequest):
    """Predict trend classification for a stock"""
    try:
        # Prepare features
        features = DataProcessor.prepare_features(request.symbol)
        
        if features.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {request.symbol}")
        
        # Predict
        prediction = ensemble_model.predict(features)
        
        return TrendPredictionResponse(
            symbol=request.symbol,
            trend_class=prediction['trend_class'],
            confidence=prediction['confidence'],
            probabilities=prediction.get('class_probabilities', {})
        )
    
    except ValueError as ve:
        # Handle cases like "Model not trained" or "Feature mismatch" gracefully
        logger.error(f"Trend prediction model/data error for {request.symbol}: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Trend prediction unexpected error for {request.symbol}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during prediction")

@router.post("/predict/price-range", response_model=PriceRangeResponse)
async def predict_price_range(request: PredictionRequest):
    """Predict probable price ranges using Monte Carlo simulation"""
    try:
        # Get historical prices
        market_data = DataProcessor.get_market_data(request.symbol, days=60)
        
        if market_data.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {request.symbol}")
        
        # Project ranges
        ranges = price_projector.project_price_range(market_data['close'], horizons=[5, 10])
        
        return PriceRangeResponse(
            symbol=request.symbol,
            ranges=ranges
        )
    
    except Exception as e:
        logger.error(f"Price range prediction error for {request.symbol}: {e}")
        raise HTTPException(status_code=500, detail=f"Price range simulation failed: {str(e)}")

@router.post("/predict/smart-money", response_model=SmartMoneyResponse)
async def predict_smart_money(request: PredictionRequest):
    """Analyze floorsheet for smart money signals"""
    try:
        # Get latest raw floorsheet data for analysis
        from data.db_connector import db
        query = """
            SELECT buyer_broker, seller_broker, quantity, rate
            FROM floorsheet
            WHERE symbol = %s AND trade_date = (SELECT MAX(trade_date) FROM floorsheet WHERE symbol = %s)
        """
        floorsheet_data = db.execute_query(query, (request.symbol, request.symbol))
        
        if not floorsheet_data:
            logger.warning(f"No floorsheet data found for {request.symbol}")
            return SmartMoneyResponse(
                symbol=request.symbol,
                signal="NEUTRAL",
                confidence=50.0,
                accumulation_score=0.0,
                broker_concentration=0.0
            )
            
        import pandas as pd
        floorsheet_df = pd.DataFrame(floorsheet_data)
        
        # Safe numeric conversion
        floorsheet_df['quantity'] = pd.to_numeric(floorsheet_df['quantity'], errors='coerce').fillna(0)
        floorsheet_df['rate'] = pd.to_numeric(floorsheet_df['rate'], errors='coerce').fillna(0)
        
        # Analyze using SmartMoneyDetector
        analysis = smart_money.analyze_floorsheet(floorsheet_df)
        
        return SmartMoneyResponse(
            symbol=request.symbol,
            signal=analysis.get('signal', 'NEUTRAL'),
            confidence=float(analysis.get('confidence', 50.0)),
            accumulation_score=float(analysis.get('accumulation_score', 0.0)),
            broker_concentration=float(analysis.get('broker_concentration', 0.0))
        )
    
    except Exception as e:
        logger.error(f"Smart money analysis error for {request.symbol}: {e}")
        # Return a neutral response instead of 500 to keep the dashboard working
        return SmartMoneyResponse(
            symbol=request.symbol,
            signal="NEUTRAL",
            confidence=50.0,
            accumulation_score=0.0,
            broker_concentration=0.0
        )

@router.get("/models/status")
async def get_model_status():
    """Get status of all ML models"""
    return {
        "ensemble_model": {
            "loaded": ensemble_model.is_trained,
            "version": ensemble_model.model_version
        },
        "price_projector": {
            "loaded": True,
            "simulations": price_projector.simulations
        },
        "smart_money_detector": {
            "loaded": True
        }
    }
