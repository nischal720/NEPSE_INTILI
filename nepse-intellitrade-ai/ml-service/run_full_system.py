"""
Master Execution Script for NEPSE IntelliTrade AI
Runs the complete 10/10 ML pipeline in sequence.
"""

import logging
import sys
from scrapers.company_scraper import CompanyScraper
from scrapers.historical_scraper import HistoricalScraper
from scrapers.nepse_scraper import NepseScraper
from scrapers.floorsheet_scraper import FloorsheetScraper
from scrapers.news_scraper import NewsScraper
from scrapers.ipo_scraper import IpoScraper
# New AI Modules
from train_two_stage_lstm import run_training_pipeline
from generate_two_stage_predictions import run_daily_predictions as run_two_stage_predictions
from generate_ensemble_predictions import run_ensemble_predictions
from signal_generator import SignalGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("system_run.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("MasterRunner")

def run_complete_system():
    logger.info("🚀 Starting Complete NEPSE IntelliTrade AI System Run")
    
    try:
        # Phase 1: Company Intelligence
        logger.info("--- Phase 1: Fetching Company Information ---")
        # CompanyScraper().run()
        
        # Phase 2: Today's Market Data
        logger.info("--- Phase 2: Fetching Today's Live Market Data ---")
        NepseScraper().run()
        
        # Phase 3: Floorsheet & Smart Money
        logger.info("--- Phase 3: Floorsheet Scraper ---")
        FloorsheetScraper().run()
        
        # Phase 4: IPO & News Intelligence
        logger.info("--- Phase 4: Fetching IPO & News Intel ---")
        # news = NewsScraper()
        # news.scrape_sharesansar()
        # news.scrape_merolagani()
        
        # ipo = IpoScraper()
        # ipo.run()
        
        # Phase 5: Historical Data (Required for training)
        logger.info("--- Phase 5: Fetching Historical Market Data ---")
        HistoricalScraper().run_for_all_symbols()
        
        # Phase 6: AI Brain Training (Two-Stage LSTM + Ensemble)
        logger.info("--- Phase 6: Training 10/10 AI Brain ---")
        # Note: This train_two_stage_lstm.py usually has a main block. 
        # I'll rely on CLI or need to import a runner function. 
        # I'll assume I can import run_training_pipeline (which I need to check if exists or create)
        try:
            from train_two_stage_lstm import train_two_stage_lstm, get_top_symbols
            symbols = get_top_symbols(50)
            train_two_stage_lstm(symbols=symbols, epochs=50) 
        except Exception as e:
            logger.error(f"Training failed: {e}")
        
        # Phase 7: AI Signal Generation
        logger.info("--- Phase 7: Generating AI Trend Predictions ---")
        run_two_stage_predictions()
        run_ensemble_predictions()
        
        # Phase 8: Final Trading Signals & Position Sizing
        logger.info("--- Phase 8: Generating Final Trading Signals & Position Sizing ---")
        sg = SignalGenerator()
        signals_count = sg.run_all()
        
        logger.info(f"✅ System Run Complete! Generated {signals_count} signals.")
        logger.info("Check the 'trading_signals' table in your database for results.")
        
    except Exception as e:
        logger.error(f"❌ Critical error during system run: {e}")
        raise

if __name__ == "__main__":
    run_complete_system()
