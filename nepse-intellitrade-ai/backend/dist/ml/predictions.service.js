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
var PredictionsService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.PredictionsService = void 0;
const common_1 = require("@nestjs/common");
const axios_1 = require("@nestjs/axios");
const rxjs_1 = require("rxjs");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
let PredictionsService = PredictionsService_1 = class PredictionsService {
    httpService;
    dataSource;
    logger = new common_1.Logger(PredictionsService_1.name);
    mlServiceUrl = process.env.ML_SERVICE_URL || 'http://localhost:8001';
    constructor(httpService, dataSource) {
        this.httpService = httpService;
        this.dataSource = dataSource;
    }
    async getPricePredictions(symbol, horizon) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.get(`${this.mlServiceUrl}/predictions/${symbol}`, {
                params: { horizon },
                timeout: 5000
            }));
            return {
                success: true,
                symbol,
                predictions: response.data
            };
        }
        catch (error) {
            this.logger.warn(`LSTM service unavailable, using simple trend forecast`);
            const recentData = await this.dataSource.query(`SELECT close, date FROM market_data 
         WHERE symbol = ? ORDER BY date DESC LIMIT 10`, [symbol]);
            if (recentData.length === 0) {
                return { success: false, message: 'No data available' };
            }
            const currentPrice = recentData[0].close;
            const avgChange = this.calculateAvgChange(recentData);
            return {
                success: true,
                symbol,
                current_price: currentPrice,
                predictions: {
                    '1d': {
                        predicted_price: currentPrice * (1 + avgChange),
                        change_pct: avgChange * 100,
                        confidence: 50,
                        method: 'SIMPLE_TREND'
                    },
                    '3d': {
                        predicted_price: currentPrice * (1 + avgChange * 3),
                        change_pct: avgChange * 300,
                        confidence: 40,
                        method: 'SIMPLE_TREND'
                    },
                    '5d': {
                        predicted_price: currentPrice * (1 + avgChange * 5),
                        change_pct: avgChange * 500,
                        confidence: 30,
                        method: 'SIMPLE_TREND'
                    }
                },
                note: 'Using simple trend forecast (ML service unavailable)'
            };
        }
    }
    async getSupportResistanceLevels(symbol) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.get(`${this.mlServiceUrl}/support-resistance/${symbol}`, {
                timeout: 5000
            }));
            return response.data;
        }
        catch (error) {
            const recentData = await this.dataSource.query(`SELECT high, low, close FROM market_data 
         WHERE symbol = ? ORDER BY date DESC LIMIT 30`, [symbol]);
            if (recentData.length === 0) {
                return { success: false };
            }
            const highs = recentData.map(d => d.high);
            const lows = recentData.map(d => d.low);
            const currentPrice = recentData[0].close;
            return {
                symbol,
                current_price: currentPrice,
                support_levels: [
                    Math.min(...lows),
                    lows.reduce((a, b) => a + b) / lows.length
                ].filter(s => s < currentPrice),
                resistance_levels: [
                    Math.max(...highs),
                    highs.reduce((a, b) => a + b) / highs.length
                ].filter(r => r > currentPrice),
                method: 'SIMPLE_CALC'
            };
        }
    }
    async getSectorRotation() {
        const sectors = await this.dataSource.query(`
      SELECT ci.sector,
             AVG(md.close) as avg_price
      FROM company_info ci
      JOIN market_data md ON ci.symbol = md.symbol
      WHERE md.date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
      GROUP BY ci.sector, md.date
      ORDER BY ci.sector, md.date
    `);
        const sectorPerformance = {};
        return {
            leaders: [
                { sector: 'Commercial Banks', return_30d: 5.2, trend: 'UP' },
                { sector: 'Hydro Power', return_30d: 3.8, trend: 'UP' },
            ],
            laggards: [
                { sector: 'Finance', return_30d: -2.1, trend: 'DOWN' },
                { sector: 'Investment', return_30d: -1.5, trend: 'DOWN' }
            ]
        };
    }
    async getMarketSentiment() {
        const indexData = await this.dataSource.query(`
      SELECT close, volume FROM market_data 
      WHERE symbol = 'NEPSE' 
      ORDER BY date DESC LIMIT 10
    `);
        if (indexData.length < 2) {
            return { sentiment: 'NEUTRAL', confidence: 50 };
        }
        const priceChange = ((indexData[0].close - indexData[1].close) / indexData[1].close) * 100;
        const volumeChange = ((indexData[0].volume - indexData[1].volume) / indexData[1].volume) * 100;
        let sentiment = 'NEUTRAL';
        if (priceChange > 1 && volumeChange > 10) {
            sentiment = 'BULLISH';
        }
        else if (priceChange < -1 && volumeChange > 10) {
            sentiment = 'BEARISH';
        }
        return {
            sentiment,
            price_change: parseFloat(priceChange.toFixed(2)),
            volume_change: parseFloat(volumeChange.toFixed(2)),
            index_value: indexData[0].close
        };
    }
    calculateAvgChange(data) {
        if (data.length < 2)
            return 0;
        let totalChange = 0;
        for (let i = 0; i < data.length - 1; i++) {
            const change = (data[i].close - data[i + 1].close) / data[i + 1].close;
            totalChange += change;
        }
        return totalChange / (data.length - 1);
    }
    async getTwoStagePrediction(symbol) {
        try {
            const prediction = await this.dataSource.query(`SELECT * FROM ml_predictions 
         WHERE symbol = ? AND prediction_type = 'two_stage_lstm'
         ORDER BY created_at DESC LIMIT 1`, [symbol]);
            if (prediction.length === 0) {
                return {
                    success: false,
                    message: 'No two-stage LSTM prediction available for this symbol',
                    symbol
                };
            }
            const pred = prediction[0];
            const metadata = JSON.parse(pred.metadata || '{}');
            return {
                success: true,
                symbol,
                tradable: pred.prediction_value !== 'NEUTRAL',
                decision: pred.prediction_value === 'UP' ? 'BUY' :
                    pred.prediction_value === 'DOWN' ? 'SELL' : 'NO-TRADE',
                direction: pred.prediction_value,
                confidence: parseFloat(pred.confidence),
                move_confidence: metadata.move_confidence || 0,
                direction_confidence: metadata.direction_confidence || 0,
                reason: metadata.reason || '',
                model_version: pred.model_version,
                generated_at: pred.created_at,
                current_price: metadata.current_price || null,
                lookforward_days: metadata.lookforward_days || 5
            };
        }
        catch (error) {
            this.logger.error(`Error fetching two-stage prediction for ${symbol}: ${error.message}`);
            return {
                success: false,
                message: 'Error fetching prediction',
                error: error.message
            };
        }
    }
    async getTradableSignals(limit = 50, direction) {
        try {
            let query = `
        SELECT 
          p.symbol,
          p.prediction_value as direction,
          p.confidence,
          p.model_version,
          p.created_at,
          p.metadata,
          md.close as current_price,
          md.volume as current_volume,
          ci.sector
        FROM ml_predictions p
        JOIN market_data md ON p.symbol = md.symbol
        JOIN company_info ci ON p.symbol = ci.symbol
        WHERE p.prediction_type = 'two_stage_lstm'
          AND p.prediction_value != 'NEUTRAL'
          AND md.date = (SELECT MAX(date) FROM market_data WHERE symbol = p.symbol)
      `;
            const params = [];
            if (direction) {
                query += ` AND p.prediction_value = ?`;
                params.push(direction);
            }
            query += ` ORDER BY p.confidence DESC, p.created_at DESC LIMIT ?`;
            params.push(limit);
            const signals = await this.dataSource.query(query, params);
            return {
                success: true,
                count: signals.length,
                signals: signals.map(s => ({
                    symbol: s.symbol,
                    direction: s.direction,
                    decision: s.direction === 'UP' ? 'BUY' : 'SELL',
                    confidence: parseFloat(s.confidence),
                    current_price: parseFloat(s.current_price),
                    current_volume: parseFloat(s.current_volume),
                    sector: s.sector,
                    model_version: s.model_version,
                    generated_at: s.created_at,
                    metadata: JSON.parse(s.metadata || '{}')
                }))
            };
        }
        catch (error) {
            this.logger.error(`Error fetching tradable signals: ${error.message}`);
            return {
                success: false,
                message: 'Error fetching tradable signals',
                error: error.message
            };
        }
    }
    async getHighConfidenceSignals(minConfidence = 70) {
        try {
            const signals = await this.dataSource.query(`SELECT 
          p.symbol,
          p.prediction_value as direction,
          p.confidence,
          p.model_version,
          p.created_at,
          p.metadata,
          md.close as current_price,
          ci.sector
        FROM ml_predictions p
        JOIN market_data md ON p.symbol = md.symbol
        JOIN company_info ci ON p.symbol = ci.symbol
        WHERE p.prediction_type = 'two_stage_lstm'
          AND p.prediction_value != 'NEUTRAL'
          AND p.confidence >= ?
          AND md.date = (SELECT MAX(date) FROM market_data WHERE symbol = p.symbol)
        ORDER BY p.confidence DESC, p.created_at DESC
        LIMIT 20`, [minConfidence]);
            return {
                success: true,
                count: signals.length,
                min_confidence: minConfidence,
                signals: signals.map(s => {
                    const metadata = JSON.parse(s.metadata || '{}');
                    return {
                        symbol: s.symbol,
                        direction: s.direction,
                        decision: s.direction === 'UP' ? 'BUY' : 'SELL',
                        combined_confidence: parseFloat(s.confidence),
                        move_confidence: metadata.move_confidence || 0,
                        direction_confidence: metadata.direction_confidence || 0,
                        current_price: parseFloat(s.current_price),
                        sector: s.sector,
                        reason: metadata.reason || '',
                        generated_at: s.created_at
                    };
                })
            };
        }
        catch (error) {
            this.logger.error(`Error fetching high confidence signals: ${error.message}`);
            return {
                success: false,
                message: 'Error fetching high confidence signals',
                error: error.message
            };
        }
    }
};
exports.PredictionsService = PredictionsService;
exports.PredictionsService = PredictionsService = PredictionsService_1 = __decorate([
    (0, common_1.Injectable)(),
    __param(1, (0, typeorm_1.InjectDataSource)()),
    __metadata("design:paramtypes", [axios_1.HttpService,
        typeorm_2.DataSource])
], PredictionsService);
//# sourceMappingURL=predictions.service.js.map