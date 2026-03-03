import { Controller, Get, Query, Param } from '@nestjs/common';
import { CircuitBreakerService } from './circuit-breaker.service';

@Controller('market/circuit')
export class CircuitBreakerController {
  constructor(private readonly circuitService: CircuitBreakerService) {}

  @Get('current')
  async getCurrentCircuits() {
    return this.circuitService.getCurrentCircuitBreakers();
  }

  @Get('history/:symbol')
  async getSymbolHistory(
    @Param('symbol') symbol: string,
    @Query('days') days?: string
  ) {
    return this.circuitService.getCircuitHistory(symbol, days ? parseInt(days) : 30);
  }

  @Get('frequent')
  async getFrequentCircuits(@Query('days') days?: string) {
    return this.circuitService.getFrequentCircuitStocks(days ? parseInt(days) : 30);
  }

  @Get('stats')
  async getCircuitStats() {
    return this.circuitService.getCircuitStatistics();
  }
}
