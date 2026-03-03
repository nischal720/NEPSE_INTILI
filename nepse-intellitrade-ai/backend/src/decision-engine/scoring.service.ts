import { Injectable } from '@nestjs/common';

interface ScoreComponents {
  trendScore: number;
  volumeScore: number;
  floorsheetScore: number;
  marketContextScore: number;  
  fundamentalPenalty: number;
}

@Injectable()
export class ScoringService {
  calculateWeightedScore(components: ScoreComponents): number {
    const {
      trendScore,
      volumeScore,
      floorsheetScore,
      marketContextScore,
      fundamentalPenalty,
    } = components;

    // Weighted scoring system
    const effectivePenalty = fundamentalPenalty === -1 ? 0 : fundamentalPenalty;
    const finalScore =
      trendScore * 0.25 +
      volumeScore * 0.15 +
      floorsheetScore * 0.3 +
      marketContextScore * 0.2 -
      effectivePenalty * 0.1;

    return Math.max(0, Math.min(100, finalScore));
  }

  classifySignal(score: number): {
    type: string;
    riskLevel: string;
    timeHorizon: string;
  } {
    if (score >= 75) {
      return {
        type: 'BUY',
        riskLevel: 'MEDIUM',
        timeHorizon: 'SHORT',
      };
    } else if (score >= 60) {
      return {
        type: 'BUY_SPECULATIVE',
        riskLevel: 'HIGH',
        timeHorizon: 'SHORT',
      };
    } else if (score >= 40) {
      return {
        type: 'WAIT',
        riskLevel: 'N/A',
        timeHorizon: 'N/A',
      };
    } else {
      return {
        type: 'AVOID',
        riskLevel: 'HIGH',
        timeHorizon: 'N/A',
      };
    }
  }

  calculateTrendScore(mlPrediction: any): number {
    if (!mlPrediction) return 50;
    
    // Use ML confidence directly
    if (mlPrediction.trend_class === 'BULLISH') {
      return mlPrediction.confidence;
    } else if (mlPrediction.trend_class === 'BEARISH') {
      return 100 - mlPrediction.confidence;
    } else {
      return 50; // SIDEWAYS
    }
  }

  calculateVolumeScore(volumeRatio: number): number {
    if (!volumeRatio) return 50;
    
    // Volume ratio > 1.2 = good, < 0.8 = bad
    if (volumeRatio >= 1.2) {
      return Math.min(100, 50 + (volumeRatio - 1) * 50);
    } else if (volumeRatio < 0.8) {
      return Math.max(0, volumeRatio * 62.5);
    } else {
      return 50 + (volumeRatio - 1) * 50;
    }
  }

  calculateFloorsheetScore(accumulationScore: number, concentration: number): number {
    // Combine accumulation and concentration
    let score = 50;
    
    // Accumulation score contribution (-100 to +100 -> 0 to 100)
    score += (accumulationScore / 100) * 40;
    
    // Concentration contribution (higher concentration = more weight)
    if (concentration > 40) {
      score += 10;
    }
    
    return Math.max(0, Math.min(100, score));
  }

  calculateMarketContextScore(marketTrend: string, sectorStrength: number): number {
    let score = 50;
    
    if (marketTrend === 'BULLISH') {
      score += 25;
    } else if (marketTrend === 'BEARISH') {
      score -= 25;
    }
    
    // Sector strength contribution
    score += (sectorStrength - 50) * 0.5;
    
    return Math.max(0, Math.min(100, score));
  }

  calculateFundamentalPenalty(fundamentals: any): number {
    if (!fundamentals || Object.keys(fundamentals).length === 0) return -1;
    
    let penalty = 0;
    
    const { eps, roe, pbRatio } = fundamentals;
    
    // Loss-making penalty
    if (eps !== undefined && eps < 0) {
      penalty += 30;
    }
    
    // Valuation stress
    if (pbRatio > 4 && roe < 10) {
      penalty += 20;
    }
    
    // Low ROE
    if (roe !== undefined && roe < 5) {
      penalty += 10;
    }
    
    return Math.min(100, penalty);
  }
}
