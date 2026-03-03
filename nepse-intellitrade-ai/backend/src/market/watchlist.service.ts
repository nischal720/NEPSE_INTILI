import { Injectable, Logger } from '@nestjs/common';
import { InjectDataSource } from '@nestjs/typeorm';
import { DataSource } from 'typeorm';

@Injectable()
export class WatchlistService {
  private readonly logger = new Logger(WatchlistService.name);

  constructor(@InjectDataSource() private dataSource: DataSource) {}

  async getAll() {
    try {
      const query = `SELECT * FROM watchlists ORDER BY created_at DESC`;
      const data = await this.dataSource.query(query);
      return { success: true, data: data.map(w => ({ ...w, symbols: JSON.parse(w.symbols) })) };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async create(name: string, symbols: string[]) {
    try {
      const query = `INSERT INTO watchlists (name, symbols) VALUES (?, ?)`;
      await this.dataSource.query(query, [name, JSON.stringify(symbols)]);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async delete(id: number) {
    try {
      const query = `DELETE FROM watchlists WHERE id = ?`;
      await this.dataSource.query(query, [id]);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async addSymbol(id: number, symbol: string) {
    try {
      const [w] = await this.dataSource.query('SELECT symbols FROM watchlists WHERE id = ?', [id]);
      const symbols = JSON.parse(w.symbols);
      if (!symbols.includes(symbol)) {
        symbols.push(symbol);
        await this.dataSource.query('UPDATE watchlists SET symbols = ? WHERE id = ?', [JSON.stringify(symbols), id]);
      }
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async removeSymbol(id: number, symbol: string) {
    try {
      const [w] = await this.dataSource.query('SELECT symbols FROM watchlists WHERE id = ?', [id]);
      let symbols = JSON.parse(w.symbols);
      symbols = symbols.filter(s => s !== symbol);
      await this.dataSource.query('UPDATE watchlists SET symbols = ? WHERE id = ?', [JSON.stringify(symbols), id]);
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }
}
