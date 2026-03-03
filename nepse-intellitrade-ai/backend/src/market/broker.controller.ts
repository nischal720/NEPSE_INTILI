import { Controller, Get, Param, Query } from '@nestjs/common';
import { BrokerService } from './broker.service';

@Controller('market/brokers')
export class BrokerController {
  constructor(private readonly brokerService: BrokerService) {}

  @Get('top-movers')
  async getTopMovers(@Query('days') days?: string) {
    return this.brokerService.getTopMovers(days ? Number(days) : 7);
  }

  @Get('analysis/:symbol')
  async getBrokerAnalysis(
    @Param('symbol') symbol: string,
    @Query('days') days?: string
  ) {
    return this.brokerService.getAnalysis(symbol, days ? Number(days) : 10);
  }

  @Get('smart-money')
  async getSmartMoneyActivity() {
    return this.brokerService.getSmartMoneyHoldings();
  }

  @Get('activity')
  async getBrokerActivity(@Query('days') days?: string) {
    return this.brokerService.getBrokerActivity(days ? Number(days) : 7);
  }

  @Get('top-instruments/:brokerId')
  async getBrokerTopInstruments(
    @Param('brokerId') brokerId: string,
    @Query('days') days?: string
  ) {
    return this.brokerService.getBrokerTopInstruments(brokerId, days ? Number(days) : 7);
  }
}
