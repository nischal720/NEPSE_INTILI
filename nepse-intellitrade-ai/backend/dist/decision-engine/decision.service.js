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
exports.DecisionService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
const trading_signal_entity_1 = require("./entities/trading-signal.entity");
const signal_generator_service_1 = require("./signal-generator.service");
const ml_client_service_1 = require("../ml/ml-client.service");
const market_service_1 = require("../market/market.service");
const fundamental_service_1 = require("../fundamental/fundamental.service");
let DecisionService = class DecisionService {
    signalsRepository;
    signalGenerator;
    mlClient;
    marketService;
    fundamentalService;
    constructor(signalsRepository, signalGenerator, mlClient, marketService, fundamentalService) {
        this.signalsRepository = signalsRepository;
        this.signalGenerator = signalGenerator;
        this.mlClient = mlClient;
        this.marketService = marketService;
        this.fundamentalService = fundamentalService;
    }
    async analyzeStock(symbol) {
        const [mlPrediction, marketData, priceRange, smartMoney, indicators, fundamentals,] = await Promise.all([
            this.mlClient.predictTrend(symbol),
            this.marketService.getLatestBySymbol(symbol),
            this.mlClient.predictPriceRange(symbol),
            this.mlClient.predictSmartMoney(symbol),
            this.marketService.getLatestIndicators(symbol),
            this.fundamentalService.getLatestBySymbol(symbol),
        ]);
        const analysisData = {
            mlPrediction,
            marketData,
            priceRange,
            floorsheetIntelligence: smartMoney,
            fundamentals,
            technicalIndicators: indicators || {
                atr: (marketData?.ltp || 0) * 0.02,
                volume_ratio: 1.0,
            },
            marketContext: {
                trend: (indicators?.emaSlope ?? 0) > 0 ? 'BULLISH' : ((indicators?.emaSlope ?? 0) < 0 ? 'BEARISH' : 'NEUTRAL'),
                sectorStrength: 50,
            },
        };
        const signal = await this.signalGenerator.generateSignal(symbol, analysisData);
        return {
            symbol,
            analysis: {
                trend: mlPrediction,
                priceRange,
                smartMoney,
                indicators,
                fundamentals,
            },
            signal: {
                type: signal.signalType,
                confidence: signal.confidence,
                riskLevel: signal.riskLevel,
                tradePlan: {
                    entry: signal.entryPrice,
                    stopLoss: signal.stopLoss,
                    target1: signal.target1,
                    target2: signal.target2,
                },
                reasoning: signal.reasoning,
                breakdown: signal.scoreBreakdown,
            },
        };
    }
    async getSignal(symbol) {
        return this.signalGenerator.getLatestSignal(symbol);
    }
    async getTopSignals(type, minConfidence) {
        return this.signalGenerator.getSignalsByType(type, minConfidence);
    }
    async getRecentSignals(limit = 20) {
        return this.signalsRepository.find({
            order: {
                signalDate: 'DESC',
                createdAt: 'DESC',
            },
            take: limit,
        });
    }
    async getAllSignals(type, minConfidence, page = 1, limit = 20) {
        const skip = (page - 1) * limit;
        const queryBuilder = this.signalsRepository.createQueryBuilder('signal');
        if (type) {
            queryBuilder.andWhere('signal.signalType = :type', { type });
        }
        if (minConfidence) {
            queryBuilder.andWhere('signal.confidence >= :minConfidence', { minConfidence });
        }
        queryBuilder
            .orderBy('signal.signalDate', 'DESC')
            .addOrderBy('signal.createdAt', 'DESC')
            .skip(skip)
            .take(limit);
        const [signals, total] = await queryBuilder.getManyAndCount();
        return {
            signals,
            total,
            page,
            totalPages: Math.ceil(total / limit),
        };
    }
};
exports.DecisionService = DecisionService;
exports.DecisionService = DecisionService = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectRepository)(trading_signal_entity_1.TradingSignal)),
    __metadata("design:paramtypes", [typeorm_2.Repository,
        signal_generator_service_1.SignalGeneratorService,
        ml_client_service_1.MlClientService,
        market_service_1.MarketService,
        fundamental_service_1.FundamentalService])
], DecisionService);
//# sourceMappingURL=decision.service.js.map