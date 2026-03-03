import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository, Between, Not, In } from 'typeorm';
import { MarketData } from './entities/market-data.entity';
import { TechnicalIndicator } from './entities/technical-indicator.entity';
import { CompanyInfo } from './entities/company-info.entity';

@Injectable()
export class MarketService {
  constructor(
    @InjectRepository(MarketData)
    private marketDataRepository: Repository<MarketData>,
    @InjectRepository(TechnicalIndicator)
    private indicatorRepository: Repository<TechnicalIndicator>,
    @InjectRepository(CompanyInfo)
    private companyInfoRepository: Repository<CompanyInfo>,
  ) {}

  async getCompanies() {
    return this.companyInfoRepository.find({
      where: {
        sector: Not(In(['Mutual Fund', 'Promoter'])),
      },
      order: { symbol: 'ASC' },
      select: ['symbol', 'name', 'sector'],
    });
  }

  async getLiveData(symbols: string[]) {
    // Get latest data for each symbol
    const data: MarketData[] = [];
    for (const symbol of symbols) {
      const latest = await this.marketDataRepository.findOne({
        where: { symbol },
        order: { date: 'DESC' },
      });
      if (latest) {
        data.push(latest);
      }
    }
    return data;
  }

  async getOHLCV(symbol: string, from: Date, to: Date) {
    return this.marketDataRepository.find({
      where: {
        symbol,
        date: Between(from, to),
      },
      order: { date: 'ASC' },
    });
  }

  async getLatestBySymbol(symbol: string) {
    return this.marketDataRepository.findOne({
      where: { symbol },
      order: { date: 'DESC' },
    });
  }

  async getAllLatest() {
    // Get latest data for all symbols
    const query = `
      SELECT m.* 
      FROM market_data m
      INNER JOIN (
        SELECT symbol, MAX(date) as max_date
        FROM market_data
        GROUP BY symbol
      ) latest ON m.symbol = latest.symbol AND m.date = latest.max_date
      ORDER BY m.symbol ASC
    `;
    return this.marketDataRepository.query(query);
  }

  async getLatestIndicators(symbol: string) {
    return this.indicatorRepository.findOne({
      where: { symbol },
      order: { date: 'DESC' },
    });
  }

  async getMarketOverview() {
    // Get NEPSE index data
    const nepseIndex = await this.marketDataRepository.query(`
      SELECT value, change_percent, volume, date
      FROM index_data
      WHERE index_name = 'NEPSE'
      ORDER BY date DESC
      LIMIT 1
    `);

    // Get market breadth (advancers vs decliners)
    const breadth = await this.marketDataRepository.query(`
      SELECT 
        COUNT(CASE WHEN change_percent > 0 THEN 1 END) as advancers,
        COUNT(CASE WHEN change_percent < 0 THEN 1 END) as decliners,
        COUNT(CASE WHEN change_percent = 0 THEN 1 END) as unchanged,
        SUM(volume) as total_volume,
        COUNT(*) as total_stocks
      FROM market_data
      WHERE date = (SELECT MAX(date) FROM market_data)
    `);

    return {
      index: nepseIndex[0] || { value: 0, change_percent: 0, volume: 0 },
      breadth: breadth[0] || { advancers: 0, decliners: 0, unchanged: 0, total_volume: 0, total_stocks: 0 },
    };
  }

  async getTopMovers(limit: number = 10) {
    const gainers = await this.marketDataRepository.query(`
      SELECT symbol, ltp, change_percent, volume, transactions
      FROM market_data
      WHERE date = (SELECT MAX(date) FROM market_data)
        AND change_percent > 0
      ORDER BY change_percent DESC
      LIMIT ?
    `, [limit]);

    const losers = await this.marketDataRepository.query(`
      SELECT symbol, ltp, change_percent, volume, transactions
      FROM market_data
      WHERE date = (SELECT MAX(date) FROM market_data)
        AND change_percent < 0
      ORDER BY change_percent ASC
      LIMIT ?
    `, [limit]);

    const volumeLeaders = await this.marketDataRepository.query(`
      SELECT symbol, ltp, change_percent, volume, transactions
      FROM market_data
      WHERE date = (SELECT MAX(date) FROM market_data)
      ORDER BY volume DESC
      LIMIT ?
    `, [limit]);

    return {
      gainers,
      losers,
      volumeLeaders,
    };
  }

  async getSectorPerformance() {
    const sectors = await this.marketDataRepository.query(`
      SELECT 
        c.sector,
        COUNT(DISTINCT m.symbol) as stock_count,
        AVG(m.change_percent) as avg_change,
        SUM(m.volume) as total_volume,
        COUNT(CASE WHEN m.change_percent > 0 THEN 1 END) as advancers,
        COUNT(CASE WHEN m.change_percent < 0 THEN 1 END) as decliners
      FROM market_data m
      JOIN company_info c ON m.symbol = c.symbol
      WHERE m.date = (SELECT MAX(date) FROM market_data)
      GROUP BY c.sector
      ORDER BY avg_change DESC
    `);

    return sectors;
  }
}
