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
exports.SignalGeneratorService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
const trading_signal_entity_1 = require("./entities/trading-signal.entity");
const rules_engine_service_1 = require("./rules-engine.service");
const scoring_service_1 = require("./scoring.service");
let SignalGeneratorService = class SignalGeneratorService {
    signalsRepository;
    rulesEngine;
    scoringService;
    constructor(signalsRepository, rulesEngine, scoringService) {
        this.signalsRepository = signalsRepository;
        this.rulesEngine = rulesEngine;
        this.scoringService = scoringService;
    }
    async generateSignal(symbol, analysisData) {
        const { mlPrediction, marketData, floorsheetIntelligence, fundamentals, technicalIndicators, marketContext, } = analysisData;
        const ruleResult = this.rulesEngine.evaluateRules({
            trend: mlPrediction?.trend_class,
            fundamentals,
            atr: technicalIndicators?.atr,
            ltp: marketData?.ltp,
            volumeRatio: technicalIndicators?.volume_ratio,
        }, marketContext);
        if (ruleResult.block && ruleResult.action !== 'PROCEED_TO_ML') {
            return this.createAvoidSignal(symbol, ruleResult.reason || 'Rules violation', marketData?.ltp);
        }
        const trendScore = this.scoringService.calculateTrendScore(mlPrediction);
        const volumeScore = this.scoringService.calculateVolumeScore(technicalIndicators?.volume_ratio);
        const floorsheetScore = this.scoringService.calculateFloorsheetScore(floorsheetIntelligence?.accumulation_score || 0, floorsheetIntelligence?.broker_concentration || 0);
        const marketContextScore = this.scoringService.calculateMarketContextScore(marketContext?.trend || 'NEUTRAL', marketContext?.sectorStrength || 50);
        const fundamentalPenalty = this.scoringService.calculateFundamentalPenalty(fundamentals);
        const finalScore = this.scoringService.calculateWeightedScore({
            trendScore,
            volumeScore,
            floorsheetScore,
            marketContextScore,
            fundamentalPenalty,
        });
        const signal = this.scoringService.classifySignal(finalScore);
        const entryPrice = marketData?.ltp || 0;
        const atr = technicalIndicators?.atr || entryPrice * 0.02;
        const stopLoss = this.rulesEngine.calculateStopLoss(entryPrice, atr);
        const targets = this.rulesEngine.calculateTargets(entryPrice, atr);
        const reasoning = this.generateReasoning({
            signal,
            floorsheetIntelligence,
            mlPrediction,
            marketContext,
            fundamentals,
            trendScore,
            volumeScore,
        });
        const tradingSignal = this.signalsRepository.create({
            symbol,
            signalDate: new Date(),
            signalType: signal.type,
            confidence: finalScore,
            riskLevel: signal.riskLevel,
            timeHorizon: signal.timeHorizon,
            entryPrice,
            stopLoss,
            target1: targets.target1,
            target2: targets.target2,
            reasoning,
            scoreBreakdown: {
                trendScore,
                volumeScore,
                floorsheetScore,
                marketContextScore,
                fundamentalPenalty,
            },
        });
        await this.signalsRepository.save(tradingSignal);
        return tradingSignal;
    }
    createAvoidSignal(symbol, reason, ltp) {
        return this.signalsRepository.create({
            symbol,
            signalDate: new Date(),
            signalType: 'AVOID',
            confidence: 0,
            riskLevel: 'HIGH',
            timeHorizon: 'N/A',
            entryPrice: ltp || 0,
            stopLoss: 0,
            target1: 0,
            target2: 0,
            reasoning: reason,
            scoreBreakdown: {},
        });
    }
    generateReasoning(data) {
        const parts = [];
        if (data.floorsheetIntelligence) {
            const { accumulation_score } = data.floorsheetIntelligence;
            if (Number(accumulation_score || 0) > 15) {
                parts.push(`Strong floorsheet accumulation (score: ${Number(accumulation_score).toFixed(1)})`);
            }
            else if (Number(accumulation_score || 0) < -15) {
                parts.push(`Floorsheet distribution detected (score: ${Number(accumulation_score).toFixed(1)})`);
            }
        }
        if (data.mlPrediction) {
            parts.push(`${data.mlPrediction.trend_class} trend (${Number(data.mlPrediction.confidence || 0).toFixed(0)}% confidence)`);
        }
        if (data.marketContext) {
            parts.push(`Market context: ${data.marketContext.trend}`);
        }
        if (data.volumeScore > 70) {
            parts.push('Strong volume confirmation');
        }
        else if (data.volumeScore < 40) {
            parts.push('Weak volume support');
        }
        if (data.fundamentals) {
            if (data.fundamentals.eps < 0) {
                parts.push('⚠️ Loss-making company');
            }
            else if (data.fundamentals.roe > 15) {
                parts.push('✓ Healthy ROE');
            }
        }
        return parts.join('. ') + '.';
    }
    async getLatestSignal(symbol) {
        return this.signalsRepository.findOne({
            where: { symbol },
            order: { signalDate: 'DESC' },
        });
    }
    async getSignalsByType(type, minConfidence = 0) {
        const query = this.signalsRepository
            .createQueryBuilder('signal')
            .where('signal.signalType = :type', { type })
            .andWhere('signal.confidence >= :minConfidence', { minConfidence })
            .orderBy('signal.signalDate', 'DESC')
            .limit(50);
        return query.getMany();
    }
};
exports.SignalGeneratorService = SignalGeneratorService;
exports.SignalGeneratorService = SignalGeneratorService = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectRepository)(trading_signal_entity_1.TradingSignal)),
    __metadata("design:paramtypes", [typeorm_2.Repository,
        rules_engine_service_1.RulesEngineService,
        scoring_service_1.ScoringService])
], SignalGeneratorService);
//# sourceMappingURL=signal-generator.service.js.map