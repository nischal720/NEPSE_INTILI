import { Injectable, Logger } from '@nestjs/common';
import { InjectDataSource } from '@nestjs/typeorm';
import { DataSource } from 'typeorm';

@Injectable()
export class IpoService {
  private readonly logger = new Logger(IpoService.name);

  constructor(@InjectDataSource() private dataSource: DataSource) {}

  async getIpoListings(limit: number = 20) {
    try {
      const query = `
        SELECT * FROM ipo_listings 
        ORDER BY listing_date DESC 
        LIMIT ?
      `;
      const data = await this.dataSource.query(query, [limit]);
      return { success: true, data };
    } catch (error) {
      this.logger.error(`Error fetching IPO listings: ${error.message}`);
      return { success: false, error: error.message };
    }
  }

  async getUpcomingIpos() {
    try {
      const query = `
        SELECT *, COALESCE(sector, 'Capital Markets') as sector 
        FROM ipo_listings 
        WHERE listing_date IS NULL OR listing_date > CURDATE()
        ORDER BY COALESCE(ipo_open_date, created_at) DESC
      `;
      const data = await this.dataSource.query(query);
      return { success: true, data };
    } catch (error) {
      this.logger.error(`Error fetching upcoming IPOs: ${error.message}`);
      return { success: false, error: error.message };
    }
  }

  async getIpoPerformance(symbol: string) {
    try {
      const query = `
        SELECT * FROM ipo_listings WHERE symbol = ?
      `;
      const [listing] = await this.dataSource.query(query, [symbol]);
      return { success: true, data: listing };
    } catch (error) {
      this.logger.error(`Error fetching IPO performance for ${symbol}: ${error.message}`);
      return { success: false, error: error.message };
    }
  }
}
