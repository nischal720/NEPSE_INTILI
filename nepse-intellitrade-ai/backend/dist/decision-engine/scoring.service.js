"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.ScoringService = void 0;
const common_1 = require("@nestjs/common");
let ScoringService = class ScoringService {
    calculateWeightedScore(components) {
        const { trendScore, volumeScore, floorsheetScore, marketContextScore, fundamentalPenalty, } = components;
        const effectivePenalty = fundamentalPenalty === -1 ? 0 : fundamentalPenalty;
        const finalScore = trendScore * 0.25 +
            volumeScore * 0.15 +
            floorsheetScore * 0.3 +
            marketContextScore * 0.2 -
            effectivePenalty * 0.1;
        return Math.max(0, Math.min(100, finalScore));
    }
    classifySignal(score) {
        if (score >= 75) {
            return {
                type: 'BUY',
                riskLevel: 'MEDIUM',
                timeHorizon: 'SHORT',
            };
        }
        else if (score >= 60) {
            return {
                type: 'BUY_SPECULATIVE',
                riskLevel: 'HIGH',
                timeHorizon: 'SHORT',
            };
        }
        else if (score >= 40) {
            return {
                type: 'WAIT',
                riskLevel: 'N/A',
                timeHorizon: 'N/A',
            };
        }
        else {
            return {
                type: 'AVOID',
                riskLevel: 'HIGH',
                timeHorizon: 'N/A',
            };
        }
    }
    calculateTrendScore(mlPrediction) {
        if (!mlPrediction)
            return 50;
        if (mlPrediction.trend_class === 'BULLISH') {
            return mlPrediction.confidence;
        }
        else if (mlPrediction.trend_class === 'BEARISH') {
            return 100 - mlPrediction.confidence;
        }
        else {
            return 50;
        }
    }
    calculateVolumeScore(volumeRatio) {
        if (!volumeRatio)
            return 50;
        if (volumeRatio >= 1.2) {
            return Math.min(100, 50 + (volumeRatio - 1) * 50);
        }
        else if (volumeRatio < 0.8) {
            return Math.max(0, volumeRatio * 62.5);
        }
        else {
            return 50 + (volumeRatio - 1) * 50;
        }
    }
    calculateFloorsheetScore(accumulationScore, concentration) {
        let score = 50;
        score += (accumulationScore / 100) * 40;
        if (concentration > 40) {
            score += 10;
        }
        return Math.max(0, Math.min(100, score));
    }
    calculateMarketContextScore(marketTrend, sectorStrength) {
        let score = 50;
        if (marketTrend === 'BULLISH') {
            score += 25;
        }
        else if (marketTrend === 'BEARISH') {
            score -= 25;
        }
        score += (sectorStrength - 50) * 0.5;
        return Math.max(0, Math.min(100, score));
    }
    calculateFundamentalPenalty(fundamentals) {
        if (!fundamentals || Object.keys(fundamentals).length === 0)
            return -1;
        let penalty = 0;
        const { eps, roe, pbRatio } = fundamentals;
        if (eps !== undefined && eps < 0) {
            penalty += 30;
        }
        if (pbRatio > 4 && roe < 10) {
            penalty += 20;
        }
        if (roe !== undefined && roe < 5) {
            penalty += 10;
        }
        return Math.min(100, penalty);
    }
};
exports.ScoringService = ScoringService;
exports.ScoringService = ScoringService = __decorate([
    (0, common_1.Injectable)()
], ScoringService);
//# sourceMappingURL=scoring.service.js.map