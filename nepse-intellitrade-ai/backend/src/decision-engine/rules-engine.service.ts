import { Injectable } from '@nestjs/common';

interface RuleResult {
  action: string;
  reason: string | null;
  block: boolean;
}

@Injectable()
export class RulesEngineService {
  evaluateRules(stockData: any, marketData: any): RuleResult {
    // Rule 1: Market trend alignment
    if (stockData.trend === 'BEARISH' && marketData.trend === 'BEARISH') {
      return {
        action: 'AVOID',
        reason: 'Bear market + bear stock - avoid buying',
        block: true,
      };
    }

    // Rule 2: Fundamental blockers
    if (stockData.fundamentals) {
      const { eps, pbRatio, netWorth } = stockData.fundamentals;
      
      // Negative net worth = absolute block
      if (netWorth < 0) {
        return {
          action: 'AVOID',
          reason: 'Negative net worth - HIGH RISK',
          block: true,
        };
      }

      // Loss-making + overvalued
      if (eps < 0 && pbRatio > 3) {
        return {
          action: 'AVOID',
          reason: 'Loss-making company with high P/B ratio',
          block: true,
        };
      }
    }

    // Rule 3: Volatility limit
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

    // Rule 4: Volume confirmation
    if (stockData.volumeRatio && stockData.volumeRatio < 0.7) {
      return {
        action: 'WAIT',
        reason: 'Low volume support - wait for confirmation',
        block: true,
      };
    }

    // All rules passed - proceed to ML scoring
    return {
      action: 'PROCEED_TO_ML',
      reason: null,
      block: false,
    };
  }

  calculatePositionSize(accountRisk: number, entryPrice: number, stopLoss: number): number {
    const riskPerShare = entryPrice - stopLoss;
    if (riskPerShare <= 0) return 0;
    return Math.floor(accountRisk / riskPerShare);
  }

  calculateTargets(entryPrice: number, atr: number): { target1: number; target2: number } {
    const ep = Number(entryPrice || 0);
    const a = Number(atr || 0);
    return {
      target1: parseFloat((ep + 2 * a).toFixed(2)),
      target2: parseFloat((ep + 3 * a).toFixed(2)),
    };
  }

  calculateStopLoss(entryPrice: number, atr: number): number {
    const ep = Number(entryPrice || 0);
    const a = Number(atr || 0);
    return parseFloat((ep - 1.5 * a).toFixed(2));
  }
}
