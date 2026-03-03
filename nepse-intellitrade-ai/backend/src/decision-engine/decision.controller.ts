import { Controller, Get, Param, Query } from '@nestjs/common';
import { DecisionService } from './decision.service';

@Controller('signals')
export class DecisionController {
  constructor(private readonly decisionService: DecisionService) {}

  @Get('analyze/:symbol')
  async analyzeStock(@Param('symbol') symbol: string) {
    return this.decisionService.analyzeStock(symbol);
  }

  @Get('all')
  async getAllSignals(
    @Query('type') type?: string,
    @Query('minConfidence') minConfidence?: string,
    @Query('page') page: string = '1',
    @Query('limit') limit: string = '20',
  ) {
    return this.decisionService.getAllSignals(
      type,
      minConfidence ? parseFloat(minConfidence) : undefined,
      parseInt(page),
      parseInt(limit),
    );
  }

  @Get('recent')
  async getRecentSignals(@Query('limit') limit: string = '20') {
    return this.decisionService.getRecentSignals(parseInt(limit));
  }

  @Get('list/all')
  async getTopSignals(
    @Query('type') type: string = 'BUY',
    @Query('minConfidence') minConfidence: number = 70,
  ) {
    return this.decisionService.getTopSignals(type, minConfidence);
  }

  @Get(':symbol')
  async getSignal(@Param('symbol') symbol: string) {
    return this.decisionService.getSignal(symbol);
  }
}
