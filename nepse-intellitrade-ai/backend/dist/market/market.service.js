"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (this && this.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};
var __param = (this && this.__param) || function (paramIndex, decorator) {
    return function (target, key) { decorator(target, key, paramIndex); }
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.MarketService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
const market_data_entity_1 = require("./entities/market-data.entity");
const technical_indicator_entity_1 = require("./entities/technical-indicator.entity");
const company_info_entity_1 = require("./entities/company-info.entity");
let MarketService = class MarketService {
    marketDataRepository;
    indicatorRepository;
    companyInfoRepository;
    constructor(marketDataRepository, indicatorRepository, companyInfoRepository) {
        this.marketDataRepository = marketDataRepository;
        this.indicatorRepository = indicatorRepository;
        this.companyInfoRepository = companyInfoRepository;
    }
    async getCompanies() {
        return this.companyInfoRepository.find({
            where: {
                sector: (0, typeorm_2.Not)((0, typeorm_2.In)(['Mutual Fund', 'Promoter'])),
            },
            order: { symbol: 'ASC' },
            select: ['symbol', 'name', 'sector'],
        });
    }
    async getLiveData(symbols) {
        const data = [];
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
    async getOHLCV(symbol, from, to) {
        return this.marketDataRepository.find({
            where: {
                symbol,
                date: (0, typeorm_2.Between)(from, to),
            },
            order: { date: 'ASC' },
        });
    }
    async getLatestBySymbol(symbol) {
        return this.marketDataRepository.findOne({
            where: { symbol },
            order: { date: 'DESC' },
        });
    }
    async getAllLatest() {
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
    async getLatestIndicators(symbol) {
        return this.indicatorRepository.findOne({
            where: { symbol },
            order: { date: 'DESC' },
        });
    }
    async getMarketOverview() {
        const nepseIndex = await this.marketDataRepository.query(`
      SELECT value, change_percent, volume, date
      FROM index_data
      WHERE index_name = 'NEPSE'
      ORDER BY date DESC
      LIMIT 1
    `);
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
    async getTopMovers(limit = 10) {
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
};
exports.MarketService = MarketService;
exports.MarketService = MarketService = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectRepository)(market_data_entity_1.MarketData)),
    __param(1, (0, typeorm_1.InjectRepository)(technical_indicator_entity_1.TechnicalIndicator)),
    __param(2, (0, typeorm_1.InjectRepository)(company_info_entity_1.CompanyInfo)),
    __metadata("design:paramtypes", [typeorm_2.Repository,
        typeorm_2.Repository,
        typeorm_2.Repository])
], MarketService);
//# sourceMappingURL=market.service.js.map