import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { TradingSignal } from './entities/trading-signal.entity';
import { SignalGeneratorService } from './signal-generator.service';
import { MlClientService } from '../ml/ml-client.service';
import { MarketService } from '../market/market.service';
import { FundamentalService } from '../fundamental/fundamental.service';

@Injectable()
export class DecisionService {
  constructor(
    @InjectRepository(TradingSignal)
    private signalsRepository: Repository<TradingSignal>,
    private signalGenerator: SignalGeneratorService,
    private mlClient: MlClientService,
    private marketService: MarketService,
    private fundamentalService: FundamentalService,
  ) {}

  async analyzeStock(symbol: string): Promise<any> {
    // Fetch all required data in parallel
    const [
      mlPrediction,
      marketData,
      priceRange,
      smartMoney,
      indicators,
      fundamentals,
    ] = await Promise.all([
      this.mlClient.predictTrend(symbol),
      this.marketService.getLatestBySymbol(symbol),
      this.mlClient.predictPriceRange(symbol),
      this.mlClient.predictSmartMoney(symbol),
      this.marketService.getLatestIndicators(symbol),
      this.fundamentalService.getLatestBySymbol(symbol),
    ]);

    // Prepare combined analysis data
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
        sectorStrength: 50, // TODO: Implement sector analysis
      },
    };

    // Generate actional trading signal using Rules Engine and Scoring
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

  async getSignal(symbol: string): Promise<TradingSignal | null> {
    return this.signalGenerator.getLatestSignal(symbol);
  }

  async getTopSignals(type: string, minConfidence: number): Promise<TradingSignal[]> {
    return this.signalGenerator.getSignalsByType(type, minConfidence);
  }

  async getRecentSignals(limit: number = 20): Promise<TradingSignal[]> {
    return this.signalsRepository.find({
      order: {
        signalDate: 'DESC',
        createdAt: 'DESC',
      },
      take: limit,
    });
  }

  async getAllSignals(
    type?: string,
    minConfidence?: number,
    page: number = 1,
    limit: number = 20,
  ): Promise<{ signals: TradingSignal[]; total: number; page: number; totalPages: number }> {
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
}
