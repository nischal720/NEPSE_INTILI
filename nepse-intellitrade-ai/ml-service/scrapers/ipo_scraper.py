import requests
from bs4 import BeautifulSoup
import logging
from datetime import datetime
import sys
import os
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.db_connector import db

logger = logging.getLogger(__name__)

class IpoScraper:
    """Scrapes upcoming IPO information from Merolagani"""
    
    URL = 'https://www.merolagani.com/Ipo.aspx?type=upcoming'

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

    def run(self):
        """Run the IPO scraper"""
        success = self.scrape_merolagani_upcoming()
        # Seed dummy data if needed for initial UI population
        self.seed_dummy_ipo_data()
        return success

    def _detect_sector(self, content):
        """Heuristic to detect sector from announcement text"""
        content = content.upper()
        if any(w in content for w in ['HYDRO', 'POWER', 'URJA']): return 'Hydro Power'
        if any(w in content for w in ['BANK', 'BANIJYA']): return 'Banking'
        if any(w in content for w in ['HOTEL', 'INN', 'RESORT']): return 'Hotel'
        if any(w in content for w in ['INVESTMENT', 'CAPITAL', 'HOLDING']): return 'Investment'
        if any(w in content for w in ['CEMENT', 'MANUFACTURING', 'STEEL']): return 'Manufacturing'
        if any(w in content for w in ['FINANCE', 'BITTA']): return 'Finance'
        if any(w in content for w in ['MICROFINANCE', 'LAGHUBITTA']): return 'Microfinance'
        if any(w in content for w in ['LIFE INSURANCE', 'BIMA']): return 'Life Insurance'
        if any(w in content for w in ['INSURANCE']): return 'Insurance'
        return 'Other'

    def _parse_nepali_date(self, date_str):
        """
        Extract approximate AD dates from Nepali date strings
        Example: "starts from 22nd - 26th Magh, 2082"
        Returns (open_date, close_date)
        """
        try:
            # Map Nepali months to approximate AD months
            # This is a heuristic - accurate conversion requires a full library
            months = {
                'Baishakh': 4, 'Jestha': 5, 'Ashad': 6, 'Shrawan': 7, 
                'Bhadra': 8, 'Ashwin': 9, 'Kartik': 10, 'Mangsir': 11,
                'Poush': 12, 'Magh': 1, 'Fagun': 2, 'Chaitra': 3
            }
            
            # Find year
            year_match = re.search(r'20(\d{2})', date_str)
            bs_year = int(year_match.group(0)) if year_match else 2081
            ad_year = bs_year - 56 # Rough approximation
            
            # Find month
            month_name = None
            for m in months.keys():
                if m in date_str:
                    month_name = m
                    break
            
            # Find days
            days = re.findall(r'(\d{1,2})(?:st|nd|rd|th)?', date_str)
            if not days:
                 # Fallback to current month if no days found
                 return datetime.now().strftime('%Y-%m-%d'), (datetime.now().replace(day=28)).strftime('%Y-%m-%d')
            
            start_day = int(days[0])
            end_day = int(days[-1]) if len(days) > 1 else start_day + 4
            
            ad_month = months.get(month_name, datetime.now().month)
            
            # Build approximate date strings
            open_date = f"{ad_year}-{ad_month:02d}-{min(start_day, 28):02d}"
            close_date = f"{ad_year}-{ad_month:02d}-{min(end_day, 28):02d}"
            
            return open_date, close_date
        except:
            # Fallback to "Upcoming" relative to now
            now = datetime.now()
            return now.strftime('%Y-%m-%d'), (now.replace(day=min(now.day + 5, 28))).strftime('%Y-%m-%d')

    def scrape_merolagani_upcoming(self):
        """Scrape upcoming IPOs from Merolagani"""
        try:
            logger.info(f"Scraping Merolagani upcoming IPOs from {self.URL}...")
            response = requests.get(self.URL, headers=self.headers, timeout=15)
            if response.status_code != 200:
                logger.error(f"Failed to fetch Merolagani IPO page: {response.status_code}")
                return False
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all media blocks in announcement list
            media_blocks = soup.select('.announcement-list .media')
            logger.info(f"Found {len(media_blocks)} IPO announcements.")
            
            count = 0
            for block in media_blocks:
                try:
                    # Extract date listed on Merolagani
                    date_tag = block.select_one('.text-muted')
                    post_date_str = date_tag.text.strip() if date_tag else None
                    
                    # Extract announcement text
                    text_tag = block.select_one('.media-body a')
                    if not text_tag:
                        continue
                        
                    content = text_tag.text.strip()
                    logger.info(f"Processing IPO announcement: {content[:50]}...")
                    
                    # Extract Company Name
                    company_match = re.search(r'^(.*?)\s+(?:is going to issue|will be issuing|Limited)', content)
                    company_name = company_match.group(1).strip() if company_match else "Unknown Company"
                    if "Limited" not in company_name and "Limited" in content[:100]:
                         company_name = content.split("Limited")[0].strip() + " Limited"
                    
                    # Detect Sector
                    sector = self._detect_sector(content)
                    
                    # Extract Units
                    units_match = re.search(r'([\d,]+\.?\d*)\s+units', content)
                    units = float(units_match.group(1).replace(',', '')) if units_match else 0.0
                    
                    # Parse Dates
                    open_date, close_date = self._parse_nepali_date(content)
                    
                    # Save to database
                    self._save_ipo(company_name, units, open_date, close_date, sector)
                    count += 1
                except Exception as e:
                    logger.error(f"Error parsing IPO block: {e}")
                    continue
            
            logger.info(f"Successfully scraped and saved {count} IPO listings.")
            return True
        except Exception as e:
            logger.error(f"Merolagani IPO scrape failed: {e}")
            return False
    def _save_ipo(self, company_name, units, open_date, close_date, sector):
        """Save extracted IPO data to database"""
        try:
            # Simple heuristic for symbol (first letters of company words)
            symbol = "".join([w[0] for w in company_name.split() if w[0].isupper()])[:6]
            if not symbol or len(symbol) < 3:
                symbol = re.sub(r'[^A-Z]', '', company_name.upper())[:4]
            
            if not symbol:
                symbol = company_name[:4].upper()
                
            query = """
                INSERT INTO ipo_listings 
                (symbol, company_name, sector, ipo_open_date, ipo_close_date, issue_size, issue_price)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                company_name = VALUES(company_name),
                sector = VALUES(sector),
                ipo_open_date = VALUES(ipo_open_date),
                ipo_close_date = VALUES(ipo_close_date),
                issue_size = VALUES(issue_size),
                updated_at = CURRENT_TIMESTAMP
            """
            issue_price = 100.0
            
            db.execute_query(query, (symbol, company_name, sector, open_date, close_date, int(units), issue_price))
            logger.info(f"Saved/Updated IPO for {symbol} ({company_name}) | Sector: {sector} | Dates: {open_date} to {close_date}")
            
        except Exception as e:
            logger.error(f"Error saving IPO for {company_name}: {e}")
    def seed_dummy_ipo_data(self):
        """Seed some realistic dummy data for IPO and Corporate Actions if they are empty"""
        try:
            # Check if empty
            count_res = db.execute_query("SELECT COUNT(*) as count FROM ipo_listings")
            count = count_res[0]['count'] if count_res else 0
            
            if count == 0:
                logger.info("Seeding dummy IPO data...")
                ipos = [
                    ('SARBTM', 'Sarbottam Cement', 'Manufacturing', '2024-01-10', '2024-01-15', 360.0, '2024-02-01', 550.0, 15.5, 52.7),
                    ('NRNM', 'Nepal Refreshment', 'Hotel', '2024-02-10', '2024-02-15', 100.0, '2024-03-05', 310.0, 25.2, 210.0),
                ]
                for ipo in ipos:
                    query = """
                        INSERT INTO ipo_listings (symbol, company_name, sector, ipo_open_date, ipo_close_date, issue_price, listing_date, listing_price, oversubscription_ratio, day1_return)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    db.execute_query(query, ipo)
        except Exception as e:
            logger.error(f"Seeding failed: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = IpoScraper()
    scraper.run()
