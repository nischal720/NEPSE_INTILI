import schedule
import time
import logging
from datetime import datetime
from scrapers.nepse_scraper import NepseScraper
from scrapers.floorsheet_scraper import FloorsheetScraper
from scrapers.historical_scraper import HistoricalScraper
from scrapers.company_scraper import CompanyScraper
from scrapers.company_scraper import CompanyScraper
from scrapers.ipo_scraper import IpoScraper
from jobs.market_status_job import update_market_status
# New AI Modules
from train_two_stage_lstm import run_training_pipeline
from generate_two_stage_predictions import run_daily_predictions as run_two_stage_predictions
from generate_ensemble_predictions import run_ensemble_predictions
from signal_generator import SignalGenerator
from features.circuit_analyzer import CircuitBreakerAnalyzer
from scrapers.news_scraper import NewsScraper
from features.broker_intelligence import BrokerIntelligence
from data.db_connector import db

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def is_trading_day():
    """
    Check if today is a NEPSE trading day (Sunday to Thursday).
    Python weekday: Mon=0, Tue=1, Wed=2, Thu=3, Fri=4, Sat=5, Sun=6
    NEPSE Trading Days: Sun(6), Mon(0), Tue(1), Wed(2), Thu(3)
    """
    today = datetime.today().weekday()
    return today in [6, 0, 1, 2, 3]

def is_market_open_from_db():
    """Check if market is open from the system_status table"""
    try:
        query = "SELECT is_market_open FROM system_status WHERE id = 1"
        result = db.execute_query(query)
        if result:
            return bool(result[0]['is_market_open'])
        return False
    except Exception as e:
        logger.error(f"Error checking market status from DB: {e}")
        return False

# ================= JOB DEFINITIONS =================

def market_status_job():
    """Check market status only on trading days"""
    if is_trading_day():
        logger.info("Trading day detected. Checking market status...")
        update_market_status()
    else:
        logger.info("Not a trading day. Skipping market status check.")

def live_index_job():
    """Scrape NEPSE index every 30s IF market is open and it's a trading day"""
    # Double check trading day to be safe, though db status should handle it
    if is_trading_day() and is_market_open_from_db():
        try:
            logger.info("Market OPEN. Scraping NEPSE Index...")
            NepseScraper().run()
        except Exception as e:
            logger.error(f"Index scraper failed: {e}")

def execute_ai_cycle(cycle_name="AI Cycle"):
    """Helper to run the standard AI Train -> Predict -> Signal loop"""
    try:
        logger.info(f"Starting {cycle_name}: Training Models...")
        run_training_pipeline()
        
        logger.info(f"Starting {cycle_name}: Generating Predictions...")
        run_two_stage_predictions()
        run_ensemble_predictions()
        
        logger.info(f"Starting {cycle_name}: Generating Signals...")
        SignalGenerator().run_all()
        logger.info(f"{cycle_name} Complete.")
    except Exception as e:
        logger.error(f"{cycle_name} failed: {e}")

def historical_data_job():
    """Scrape historical data AND update AI models every 15m IF market is open"""
    if is_trading_day() and is_market_open_from_db():
        try:
            logger.info("Market OPEN. Starting 15m Intraday Cycle...")
            
            # 1. Sync Historical Data
            logger.info("Step 1: Syncing Historical Data...")
            HistoricalScraper().run_for_all_symbols()
            
            # 1.5 Sync Floorsheet Data
            logger.info("Step 1.5: Syncing Floorsheet Data...")
            FloorsheetScraper().run()

            # 1.6 Run Circuit Check (Intraday)
            circuit_job()
            
            # 2-4. Run AI Cycle
            execute_ai_cycle("Intraday 15m Cycle")
            
        except Exception as e:
            logger.error(f"Intraday cycle failed: {e}")

def hourly_training_job():
    """Explicit training at top of hour during market open"""
    if is_trading_day() and is_market_open_from_db():
        logger.info("Top of Hour. Running Explicit AI Training...")
        execute_ai_cycle("Hourly Training")

def daily_5pm_training_job():
    """Daily 5 PM Training (Runs daily)"""
    logger.info("5 PM Daily. Running Daily AI Training...")
    execute_ai_cycle("Daily 5PM Cycle")

def floorsheet_job():
    """Scrape floorsheet data at fixed intervals"""
    try:
        logger.info("Running Scheduled Floorsheet Scrape...")
        FloorsheetScraper().run()
    except Exception as e:
        logger.error(f"Floorsheet scraper failed: {e}")

def ipo_job():
    """Scrape IPO data daily"""
    try:
        logger.info("Running Scheduled IPO Scrape...")
        IpoScraper().run()
    except Exception as e:
        logger.error(f"IPO scraper failed: {e}")

def company_job():
    """Scrape company data once a month (on the 1st)"""
    if datetime.today().day == 1:
        try:
            logger.info("It's the 1st of the month. Running Company Scraper...")
            CompanyScraper().run()
        except Exception as e:
            logger.error(f"Company scraper failed: {e}")
    else:
        logger.info("Not the 1st of the month. Skipping Company Scraper.")

def news_job():
    """Scrape financial news several times a day"""
    try:
        logger.info("Running Scheduled News Scraper...")
        NewsScraper().scrape_sharesansar()
        NewsScraper().scrape_merolagani()
    except Exception as e:
        logger.error(f"News scraper failed: {e}")

def broker_job():
    """Analyze broker activity for all active symbols"""
    try:
        logger.info("Running Scheduled Broker Activity Analysis...")
        latest_date_query = "SELECT MAX(trade_date) as max_date FROM floorsheet"
        res = db.execute_query(latest_date_query)
        if res and res[0]['max_date']:
            target_date = res[0]['max_date']
            symbols_query = "SELECT DISTINCT symbol FROM floorsheet WHERE trade_date = %s"
            symbols = [r['symbol'] for r in db.execute_query(symbols_query, (target_date,))]
            
            bi = BrokerIntelligence()
            for symbol in symbols:
                bi.save_broker_activity(symbol, target_date)
            logger.info(f"Broker analysis complete for {target_date}")
    except Exception as e:
        logger.error(f"Broker intelligence job failed: {e}")

def circuit_job(trade_date=None):
    """Check for circuit breakers"""
    try:
        logger.info(f"Running Scheduled Circuit Check for {trade_date or 'today'}...")
        CircuitBreakerAnalyzer().check_circuit_breakers(trade_date)
    except Exception as e:
        logger.error(f"Circuit check job failed: {e}")

def ai_pipeline_job():
    """End of Day pipeline (Legacy/Backup)"""
    if is_trading_day():
        try:
            logger.info("End of Trading Day. Running Full System Backup...")
            from run_full_system import run_complete_system
            run_complete_system()
        except Exception as e:
            logger.error(f"AI Pipeline failed: {e}")


def run_scheduler():
    logger.info("Starting Advanced NEPSE IntelliTrade Scheduler")
    logger.info("Configuration (Updated):")
    logger.info(" - Market Check: Sun-Thu @ 11:00 AM & 3:01 PM")
    logger.info(" - Live Index: Every 30s (Conditional)")
    logger.info(" - Historical+Train: Every 15m (Conditional)")
    logger.info(" - Explicit Train: 12PM, 1PM, 2PM, 3PM (Conditional)")
    logger.info(" - Daily Train: 5PM")
    logger.info(" - Floorsheet: Daily @ 12 PM, 2 PM, 5 PM")
    logger.info(" - IPO: Daily @ 5 PM")
    logger.info(" - Company: Monthly (1st) @ 10 AM")

    # 1. Market Status (Sun-Thu only)
    schedule.every().day.at("11:00").do(market_status_job)
    schedule.every().day.at("15:01").do(market_status_job)

    # 2. Conditional Jobs (high frequency)
    schedule.every(30).seconds.do(live_index_job)
    schedule.every(15).minutes.do(historical_data_job)

    # 2.5 Explicit Hourly Training (Market Open)
    schedule.every().day.at("12:00").do(hourly_training_job)
    schedule.every().day.at("13:00").do(hourly_training_job)
    schedule.every().day.at("14:00").do(hourly_training_job)
    schedule.every().day.at("15:00").do(hourly_training_job)

    # 3. Fixed Daily Jobs
    # Floorsheet & Broker Analysis
    schedule.every().day.at("12:00").do(floorsheet_job)
    schedule.every().day.at("14:00").do(floorsheet_job)
    schedule.every().day.at("17:00").do(floorsheet_job)
    schedule.every().day.at("17:15").do(broker_job)

    # News 
    schedule.every().day.at("10:00").do(news_job)
    schedule.every().day.at("15:30").do(news_job)
    schedule.every().day.at("18:30").do(news_job)

    # IPO
    schedule.every().day.at("17:00").do(ipo_job)

    # 5 PM Daily Training
    schedule.every().day.at("17:00").do(daily_5pm_training_job)

    # End of Day Circuit Check
    schedule.every().day.at("16:00").do(circuit_job)

    # Company (Monthly check inside)
    schedule.every().day.at("10:00").do(company_job)

    # 4. End of Day Analysis (Backup)
    schedule.every().day.at("17:30").do(ai_pipeline_job)


    # Initial Startup Check
    market_status_job()

    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    run_scheduler()
