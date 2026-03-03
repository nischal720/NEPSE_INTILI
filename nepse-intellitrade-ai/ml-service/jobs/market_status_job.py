import requests
import logging
from data.db_connector import db
from datetime import datetime

logger = logging.getLogger(__name__)

def update_market_status():
    """Fetch market status from Chukul and store in database"""
    url = "https://chukul.com/api/tools/market/status/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://chukul.com/",
    }
    
    try:
        logger.info(f"Checking market status from {url}")
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            is_open = data.get('is_open', False)
            
            # Update database
            query = "UPDATE system_status SET is_market_open = %s, last_updated = CURRENT_TIMESTAMP WHERE id = 1"
            db.execute_query(query, (is_open,))
            
            status_str = "OPEN" if is_open else "CLOSED"
            logger.info(f"Market status updated: {status_str}")
            return is_open
        else:
            logger.error(f"Failed to fetch market status: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"Error updating market status: {e}")
        return False

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    update_market_status()
