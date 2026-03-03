import { Controller, Get, Param, Query } from '@nestjs/common';
import { PredictionsService } from './predictions.service';

@Controller('ml')
export class PredictionsController {
  constructor(private readonly predictionsService: PredictionsService) {}

  @Get('predictions/:symbol')
  async getPredictions(
    @Param('symbol') symbol: string,
    @Query('horizon') horizon?: string
  ) {
    return this.predictionsService.getPricePredictions(symbol, horizon);
  }

  @Get('support-resistance/:symbol')
  async getSupportResistance(@Param('symbol') symbol: string) {
    return this.predictionsService.getSupportResistanceLevels(symbol);
  }

  @Get('sector-rotation')
  async getSectorRotation() {
    return this.predictionsService.getSectorRotation();
  }

  @Get('market-sentiment')
  async getMarketSentiment() {
    return this.predictionsService.getMarketSentiment();
  }

  // Two-Stage LSTM Endpoints
  @Get('two-stage/:symbol')
  async getTwoStagePrediction(@Param('symbol') symbol: string) {
    return this.predictionsService.getTwoStagePrediction(symbol);
  }

  @Get('tradable-signals')
  async getTradableSignals(
    @Query('limit') limit?: number,
    @Query('direction') direction?: 'UP' | 'DOWN'
  ) {
    return this.predictionsService.getTradableSignals(limit, direction);
  }

  @Get('high-confidence-signals')
  async getHighConfidenceSignals(
    @Query('min_confidence') minConfidence?: number
  ) {
    return this.predictionsService.getHighConfidenceSignals(minConfidence);
  }
}

