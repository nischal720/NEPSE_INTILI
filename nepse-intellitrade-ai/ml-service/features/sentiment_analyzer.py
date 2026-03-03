"""
News Sentiment Analyzer
Scrapes financial news and analyzes sentiment for NEPSE stocks
"""
import requests
from bs4 import BeautifulSoup
import logging
from datetime import datetime
import pandas as pd
from data.db_connector import db

logger = logging.getLogger(__name__)

class NewsSentimentAnalyzer:
    """Scrape and analyze sentiment from NEPSE news"""
    
    SOURCES = {
        'ShareSansar': 'https://www.sharesansar.com/category/latest',
        'Merolagani': 'https://merolagani.com/NewsList.aspx'
    }
    
    def __init__(self):
        pass
    
    def scrape_latest_news(self):
        """Scrape latest news headlines (Demonstration with ShareSansar)"""
        try:
            url = self.SOURCES['ShareSansar']
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            news_items = []
            # This is a simplified scraper logic
            for item in soup.select('.featured-news-list .news-title'):
                title = item.text.strip()
                link = item.find('a')['href'] if item.find('a') else ''
                
                # Basic sentiment analysis (Keyword based for now)
                sentiment, score = self._analyze_text_sentiment(title)
                
                news_items.append({
                    'headline': title,
                    'url': link,
                    'sentiment': sentiment,
                    'score': score,
                    'source': 'ShareSansar',
                    'date': datetime.now()
                })
            
            self._save_news(news_items)
            return news_items
        except Exception as e:
            logger.error(f"News scraping failed: {e}")
            return []

    def _analyze_text_sentiment(self, text: str):
        """Simple keyword-based sentiment analysis for NEPSE context"""
        positive_keywords = ['profit', 'bonus', 'dividend', 'growth', 'rise', 'bullish', 'increase', 'success', 'listing', 'approved']
        negative_keywords = ['loss', 'drop', 'fall', 'bearish', 'decrease', 'decline', 'rejected', 'penalty', 'crisis', 'down']
        
        text = text.lower()
        pos_count = sum(1 for word in positive_keywords if word in text)
        neg_count = sum(1 for word in negative_keywords if word in text)
        
        if pos_count > neg_count:
            return 'POSITIVE', 0.5 + (pos_count * 0.1)
        elif neg_count > pos_count:
            return 'NEGATIVE', -0.5 - (neg_count * 0.1)
        else:
            return 'NEUTRAL', 0.0

    def _save_news(self, news_items):
        """Save news to news_sentiment table"""
        for item in news_items:
            try:
                query = """
                    INSERT INTO news_sentiment (headline, source, published_date, sentiment_score, sentiment_label, url)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                db.execute_update(query, (
                    item['headline'], item['source'], item['date'], 
                    item['score'], item['sentiment'], item['url']
                ))
            except Exception as e:
                # Headline might exist, ignore duplicate
                pass

    def get_symbol_sentiment(self, symbol: str):
        """Fetch latest sentiment for a specific symbol"""
        query = """
            SELECT AVG(sentiment_score) as avg_score, COUNT(*) as news_count
            FROM news_sentiment
            WHERE headline LIKE %s OR headline LIKE %s
            AND published_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
        """
        result = db.execute_query(query, (f"%{symbol}%", f"%{symbol.lower()}%"))
        return result[0] if result else {'avg_score': 0, 'news_count': 0}
