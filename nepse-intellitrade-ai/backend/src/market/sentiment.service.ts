import { Injectable, Logger } from '@nestjs/common';
import { InjectDataSource } from '@nestjs/typeorm';
import { DataSource } from 'typeorm';

@Injectable()
export class SentimentService {
  private readonly logger = new Logger(SentimentService.name);

  constructor(@InjectDataSource() private dataSource: DataSource) {}

  async getLatestNews(limit: number = 10) {
    try {
      const query = `SELECT * FROM news_sentiment ORDER BY published_date DESC LIMIT ?`;
      const data = await this.dataSource.query(query, [limit]);
      return { success: true, data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async getSymbolSentiment(symbol: string) {
    try {
      const query = `
        SELECT 
            AVG(sentiment_score) as avg_score,
            COUNT(*) as news_count,
            SUM(CASE WHEN sentiment_label = 'POSITIVE' THEN 1 ELSE 0 END) as positive_count,
            SUM(CASE WHEN sentiment_label = 'NEGATIVE' THEN 1 ELSE 0 END) as negative_count
        FROM news_sentiment
        WHERE (headline LIKE ? OR headline LIKE ?)
        AND published_date >= DATE_SUB((SELECT COALESCE(MAX(published_date), CURDATE()) FROM news_sentiment), INTERVAL 7 DAY)
      `;
      const [result] = await this.dataSource.query(query, [`%${symbol}%`, `%${symbol.toLowerCase()}%`]);
      return { success: true, symbol, ...result };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async getMarketOverview() {
    try {
      const query = `
        SELECT 
            AVG(sentiment_score) as market_sentiment_score,
            COUNT(*) as total_news_7d
        FROM news_sentiment
        WHERE published_date >= DATE_SUB((SELECT COALESCE(MAX(published_date), CURDATE()) FROM news_sentiment), INTERVAL 7 DAY)
      `;
      const [result] = await this.dataSource.query(query);
      return { success: true, ...result };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }
}
