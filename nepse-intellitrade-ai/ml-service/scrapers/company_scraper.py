import requests
import json
from data.db_connector import db
import logging

logger = logging.getLogger(__name__)

class CompanyScraper:
    """Scraper for NEPSE company information from Chukul API"""
    
    def __init__(self):
        self.sectors_url = "https://chukul.com/api/sector/"
        self.symbols_url = "https://chukul.com/api/data/symbol/"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://chukul.com/",
            "Origin": "https://chukul.com"
        }

    def fetch_sectors(self):
        """Fetch sector names and IDs"""
        try:
            logger.info(f"Fetching sectors from {self.sectors_url}")
            response = requests.get(self.sectors_url, headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                # Map sector_id -> sector_name
                return {item['id']: item['name'] for item in data}
            else:
                logger.error(f"Failed to fetch sectors: {response.status_code}")
                return {}
        except Exception as e:
            logger.error(f"Error fetching sectors: {e}")
            return {}

    def fetch_companies(self):
        """Fetch all companies/symbols"""
        try:
            logger.info(f"Fetching companies from {self.symbols_url}")
            response = requests.get(self.symbols_url, headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to fetch companies: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error fetching companies: {e}")
            return []

    def run(self):
        """Run the scraper and save to database"""
        logger.info("Starting company information scraper...")
        
        # 1. Get Sectors
        sector_map = self.fetch_sectors()
        if not sector_map:
            logger.error("Could not fetch sectors, skipping...")
            return 0
            
        # 2. Get Companies
        companies = self.fetch_companies()
        if not companies:
            logger.error("Could not fetch companies, skipping...")
            return 0
            
        # 3. Save to Database
        saved_count = 0
        for comp in companies:
            try:
                symbol = comp.get('symbol')
                name = comp.get('name')
                sector_id = comp.get('sector_id')
                sector_name = sector_map.get(sector_id, "Unknown")
                
                query = """
                    INSERT INTO company_info (symbol, name, sector)
                    VALUES (%s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                    name = VALUES(name), sector = VALUES(sector)
                """
                db.execute_query(query, (symbol, name, sector_name))
                saved_count += 1
            except Exception as e:
                logger.error(f"Error saving company {comp.get('symbol', 'Unknown')}: {e}")
                continue
                
        logger.info(f"Successfully saved {saved_count} companies to company_info table.")
        return saved_count

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = CompanyScraper()
    scraper.run()
