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
var SentimentService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.SentimentService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
let SentimentService = SentimentService_1 = class SentimentService {
    dataSource;
    logger = new common_1.Logger(SentimentService_1.name);
    constructor(dataSource) {
        this.dataSource = dataSource;
    }
    async getLatestNews(limit = 10) {
        try {
            const query = `SELECT * FROM news_sentiment ORDER BY published_date DESC LIMIT ?`;
            const data = await this.dataSource.query(query, [limit]);
            return { success: true, data };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
    async getSymbolSentiment(symbol) {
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
        }
        catch (error) {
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
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
};
exports.SentimentService = SentimentService;
exports.SentimentService = SentimentService = SentimentService_1 = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectDataSource)()),
    __metadata("design:paramtypes", [typeorm_2.DataSource])
], SentimentService);
//# sourceMappingURL=sentiment.service.js.map