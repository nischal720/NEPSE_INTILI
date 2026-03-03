from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import logging
import threading
from scheduler import run_scheduler

# Import routes
from api.prediction_routes import router as prediction_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="NEPSE IntelliTrade AI - ML Service",
    description="Machine Learning service for stock trend prediction and analysis",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://localhost:4000",
        "http://172.16.16.78:3000",
        "http://172.16.16.78:4000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
# Include routers
app.include_router(prediction_router, prefix="/api/ml", tags=["predictions"])

@app.on_event("startup")
async def startup_event():
    """Start the scheduler in a background thread"""
    logger.info("Starting Scheduler in background thread...")
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    logger.info("Scheduler thread started")

from fastapi import BackgroundTasks
from run_full_system import run_complete_system

@app.post("/api/ml/refresh")
async def refresh_market_data(background_tasks: BackgroundTasks):
    """Trigger a full system run in the background"""
    logger.info("Manual refresh triggered")
    background_tasks.add_task(run_complete_system)
    return {"message": "System refresh started in background", "status": "success"}

@app.post("/api/ml/refresh/index")
async def refresh_index_only(background_tasks: BackgroundTasks):
    """Trigger only the NEPSE index refresh"""
    from scrapers.nepse_scraper import NepseScraper
    def job():
        try:
            scraper = NepseScraper()
            target_date = scraper.get_target_date()
            index_data = scraper.scrape_index_data(target_date)
            scraper.save_index_data(index_data)
            logger.info(f"Index refresh complete for {target_date}")
        except Exception as e:
            logger.error(f"Manual index refresh failed: {e}")

    background_tasks.add_task(job)
    return {"message": "Index refresh started in background", "status": "success"}

@app.get("/")
async def root():
    return {
        "service": "NEPSE IntelliTrade AI - ML Service",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
