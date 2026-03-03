import requests
from bs4 import BeautifulSoup
import logging
from datetime import datetime
import sys
import os

# Add parent directory to path to import db
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.db_connector import db

logger = logging.getLogger(__name__)

class NewsScraper:
    """Scrapes financial news from NEPSE portals"""
    
    SOURCES = {
        'ShareSansar': 'https://www.sharesansar.com/category/latest',
        'Merolagani': 'https://merolagani.com/NewsList.aspx'
    }

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def scrape_sharesansar(self):
        """Scrape news from ShareSansar"""
        try:
            logger.info("Scraping ShareSansar news...")
            response = requests.get(self.SOURCES['ShareSansar'], headers=self.headers, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            news_items = []
            # ShareSansar structure: row with news-title
            for item in soup.select('.featured-news-list'):
                title_tag = item.select_one('.news-title a')
                date_tag = item.select_one('.text-org')
                
                if title_tag:
                    headline = title_tag.text.strip()
                    url = title_tag['href']
                    news_date = date_tag.text.strip() if date_tag else datetime.now().strftime('%Y-%m-%d')
                    
                    sentiment, score = self._analyze_sentiment(headline)
                    
                    news_items.append({
                        'headline': headline,
                        'url': url,
                        'source': 'ShareSansar',
                        'published_date': news_date,
                        'sentiment_label': sentiment,
                        'sentiment_score': score
                    })
            
            self._save_to_db(news_items)
            return news_items
        except Exception as e:
            logger.error(f"ShareSansar scrape failed: {e}")
            return []

    def scrape_merolagani(self):
        """Scrape news from Merolagani"""
        try:
            logger.info("Scraping Merolagani news...")
            response = requests.get(self.SOURCES['Merolagani'], headers=self.headers, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            news_items = []
            # Merolagani structure: media-body or similar
            for item in soup.select('.media-body'):
                title_tag = item.select_one('a')
                date_tag = item.select_one('.media-label')
                
                if title_tag:
                    headline = title_tag.text.strip()
                    url = "https://merolagani.com" + title_tag['href'] if title_tag['href'].startswith('/') else title_tag['href']
                    news_date = date_tag.text.strip() if date_tag else datetime.now().strftime('%Y-%m-%d')
                    
                    sentiment, score = self._analyze_sentiment(headline)
                    
                    news_items.append({
                        'headline': headline,
                        'url': url,
                        'source': 'Merolagani',
                        'published_date': news_date,
                        'sentiment_label': sentiment,
                        'sentiment_score': score
                    })
            
            self._save_to_db(news_items)
            return news_items
        except Exception as e:
            logger.error(f"Merolagani scrape failed: {e}")
            return []

    def _analyze_sentiment(self, text):
        """Basic keyword-based sentiment for NEPSE context"""
        pos_keywords = ['profit', 'bonus', 'dividend', 'growth', 'rise', 'bullish', 'up', 'increase', 'success', 'approved', 'higher']
        neg_keywords = ['loss', 'drop', 'fall', 'bearish', 'down', 'decrease', 'decline', 'rejected', 'penalty', 'lower', 'crisis']
        
        text = text.lower()
        pos_score = sum(1 for k in pos_keywords if k in text)
        neg_score = sum(1 for k in neg_keywords if k in text)
        
        if pos_score > neg_score:
            return 'POSITIVE', 0.1 * pos_score
        elif neg_score > pos_score:
            return 'NEGATIVE', -0.1 * neg_score
        else:
            return 'NEUTRAL', 0.0

    def _save_to_db(self, items):
        """Save news to news_sentiment table"""
        for item in items:
            try:
                # Use INSERT IGNORE or handle duplicates via url
                query = """
                    INSERT INTO news_sentiment (headline, source, published_date, sentiment_score, sentiment_label, url)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE sentiment_score = VALUES(sentiment_score)
                """
                # Handle dates: Merolagani and ShareSansar have varied formats, simplified here
                db.execute_query(query, (
                    item['headline'], item['source'], datetime.now(), # Using now() for simplicity since parsing varied formats is complex
                    item['sentiment_score'], item['sentiment_label'], item['url']
                ))
            except Exception as e:
                logger.debug(f"Failed to save news item: {e}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    scraper = NewsScraper()
    scraper.scrape_sharesansar()
    scraper.scrape_merolagani()
