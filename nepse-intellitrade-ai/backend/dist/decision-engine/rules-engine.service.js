"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.RulesEngineService = void 0;
const common_1 = require("@nestjs/common");
let RulesEngineService = class RulesEngineService {
    evaluateRules(stockData, marketData) {
        if (stockData.trend === 'BEARISH' && marketData.trend === 'BEARISH') {
            return {
                action: 'AVOID',
                reason: 'Bear market + bear stock - avoid buying',
                block: true,
            };
        }
        if (stockData.fundamentals) {
            const { eps, pbRatio, netWorth } = stockData.fundamentals;
            if (netWorth < 0) {
                return {
                    action: 'AVOID',
                    reason: 'Negative net worth - HIGH RISK',
                    block: true,
                };
            }
            if (eps < 0 && pbRatio > 3) {
                return {
                    action: 'AVOID',
                    reason: 'Loss-making company with high P/B ratio',
                    block: true,
                };
            }
        }
        if (stockData.atr && stockData.ltp) {
            const volatilityPercent = (stockData.atr / stockData.ltp) * 100;
            if (volatilityPercent > 5) {
                return {
                    action: 'REDUCE_POSITION',
                    reason: `High volatility (${volatilityPercent.toFixed(2)}% ATR) - reduce position size`,
                    block: false,
                };
            }
        }
        if (stockData.volumeRatio && stockData.volumeRatio < 0.7) {
            return {
                action: 'WAIT',
                reason: 'Low volume support - wait for confirmation',
                block: true,
            };
        }
        return {
            action: 'PROCEED_TO_ML',
            reason: null,
            block: false,
        };
    }
    calculatePositionSize(accountRisk, entryPrice, stopLoss) {
        const riskPerShare = entryPrice - stopLoss;
        if (riskPerShare <= 0)
            return 0;
        return Math.floor(accountRisk / riskPerShare);
    }
    calculateTargets(entryPrice, atr) {
        const ep = Number(entryPrice || 0);
        const a = Number(atr || 0);
        return {
            target1: parseFloat((ep + 2 * a).toFixed(2)),
            target2: parseFloat((ep + 3 * a).toFixed(2)),
        };
    }
    calculateStopLoss(entryPrice, atr) {
        const ep = Number(entryPrice || 0);
        const a = Number(atr || 0);
        return parseFloat((ep - 1.5 * a).toFixed(2));
    }
};
exports.RulesEngineService = RulesEngineService;
exports.RulesEngineService = RulesEngineService = __decorate([
    (0, common_1.Injectable)()
], RulesEngineService);
//# sourceMappingURL=rules-engine.service.js.map