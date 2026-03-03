import { Injectable, Logger } from '@nestjs/common';
import { InjectDataSource } from '@nestjs/typeorm';
import { DataSource } from 'typeorm';

@Injectable()
export class CorporateService {
  private readonly logger = new Logger(CorporateService.name);

  constructor(@InjectDataSource() private dataSource: DataSource) {}

  async getActions(type?: string) {
    try {
      let query = `SELECT * FROM corporate_actions`;
      const params: any[] = [];
      if (type) {
        query += ` WHERE action_type = ?`;
        params.push(type);
      }
      query += ` ORDER BY announcement_date DESC LIMIT 50`;
      const data = await this.dataSource.query(query, params);
      return { success: true, data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async getUpcomingBookClosures() {
    try {
      const query = `
        SELECT * FROM corporate_actions 
        WHERE book_closure_date >= CURDATE()
        ORDER BY book_closure_date ASC
      `;
      const data = await this.dataSource.query(query);
      return { success: true, data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async getActionsBySymbol(symbol: string) {
    try {
      const query = `SELECT * FROM corporate_actions WHERE symbol = ? ORDER BY announcement_date DESC`;
      const data = await this.dataSource.query(query, [symbol]);
      return { success: true, symbol, data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }
}
