import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { TradingSignal } from './entities/trading-signal.entity';
import { RulesEngineService } from './rules-engine.service';
import { ScoringService } from './scoring.service';

@Injectable()
export class SignalGeneratorService {
  constructor(
    @InjectRepository(TradingSignal)
    private signalsRepository: Repository<TradingSignal>,
    private rulesEngine: RulesEngineService,
    private scoringService: ScoringService,
  ) {}

  async generateSignal(symbol: string, analysisData: any): Promise<TradingSignal> {
    // Extract data
    const {
      mlPrediction,
      marketData,
      floorsheetIntelligence,
      fundamentals,
      technicalIndicators,
      marketContext,
    } = analysisData;

    // Step 1: Apply hard rules
    const ruleResult = this.rulesEngine.evaluateRules(
      {
        trend: mlPrediction?.trend_class,
        fundamentals,
        atr: technicalIndicators?.atr,
        ltp: marketData?.ltp,
        volumeRatio: technicalIndicators?.volume_ratio,
      },
      marketContext,
    );

    // If blocked by rules, generate AVOID signal
    if (ruleResult.block && ruleResult.action !== 'PROCEED_TO_ML') {
      return this.createAvoidSignal(symbol, ruleResult.reason || 'Rules violation', marketData?.ltp);
    }

    // Step 2: Calculate scores
    const trendScore = this.scoringService.calculateTrendScore(mlPrediction);
    const volumeScore = this.scoringService.calculateVolumeScore(technicalIndicators?.volume_ratio);
    const floorsheetScore = this.scoringService.calculateFloorsheetScore(
      floorsheetIntelligence?.accumulation_score || 0,
      floorsheetIntelligence?.broker_concentration || 0,
    );
    const marketContextScore = this.scoringService.calculateMarketContextScore(
      marketContext?.trend || 'NEUTRAL',
      marketContext?.sectorStrength || 50,
    );
    const fundamentalPenalty = this.scoringService.calculateFundamentalPenalty(fundamentals);

    // Step 3: Calculate final score
    const finalScore = this.scoringService.calculateWeightedScore({
      trendScore,
      volumeScore,
      floorsheetScore,
      marketContextScore,
      fundamentalPenalty,
    });

    // Step 4: Classify signal
    const signal = this.scoringService.classifySignal(finalScore);

    // Step 5: Calculate trade plan
    const entryPrice = marketData?.ltp || 0;
    const atr = technicalIndicators?.atr || entryPrice * 0.02;
    const stopLoss = this.rulesEngine.calculateStopLoss(entryPrice, atr);
    const targets = this.rulesEngine.calculateTargets(entryPrice, atr);

    // Step 6: Generate reasoning
    const reasoning = this.generateReasoning({
      signal,
      floorsheetIntelligence,
      mlPrediction,
      marketContext,
      fundamentals,
      trendScore,
      volumeScore,
    });

    // Step 7: Create signal entity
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

    // Save to database
    await this.signalsRepository.save(tradingSignal);

    return tradingSignal;
  }

  private createAvoidSignal(symbol: string, reason: string, ltp: number): TradingSignal {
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

  private generateReasoning(data: any): string {
    const parts: string[] = [];

    // Floorsheet
    if (data.floorsheetIntelligence) {
      const { accumulation_score } = data.floorsheetIntelligence;
      if (Number(accumulation_score || 0) > 15) {
        parts.push(`Strong floorsheet accumulation (score: ${Number(accumulation_score).toFixed(1)})`);
      } else if (Number(accumulation_score || 0) < -15) {
        parts.push(`Floorsheet distribution detected (score: ${Number(accumulation_score).toFixed(1)})`);
      }
    }

    // ML Trend
    if (data.mlPrediction) {
      parts.push(
        `${data.mlPrediction.trend_class} trend (${Number(data.mlPrediction.confidence || 0).toFixed(0)}% confidence)`,
      );
    }

    // Market context
    if (data.marketContext) {
      parts.push(`Market context: ${data.marketContext.trend}`);
    }

    // Volume
    if (data.volumeScore > 70) {
      parts.push('Strong volume confirmation');
    } else if (data.volumeScore < 40) {
      parts.push('Weak volume support');
    }

    // Fundamentals
    if (data.fundamentals) {
      if (data.fundamentals.eps < 0) {
        parts.push('⚠️ Loss-making company');
      } else if (data.fundamentals.roe > 15) {
        parts.push('✓ Healthy ROE');
      }
    }

    return parts.join('. ') + '.';
  }

  async getLatestSignal(symbol: string): Promise<TradingSignal | null> {
    return this.signalsRepository.findOne({
      where: { symbol },
      order: { signalDate: 'DESC' },
    });
  }

  async getSignalsByType(type: string, minConfidence: number = 0): Promise<TradingSignal[]> {
    const query = this.signalsRepository
      .createQueryBuilder('signal')
      .where('signal.signalType = :type', { type })
      .andWhere('signal.confidence >= :minConfidence', { minConfidence })
      .orderBy('signal.signalDate', 'DESC')
      .limit(50);

    return query.getMany();
  }
}
