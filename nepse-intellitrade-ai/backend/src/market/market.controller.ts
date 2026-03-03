import { Controller, Get, Query, Param, Post } from '@nestjs/common';
import { MarketService } from './market.service';
import { MlClientService } from '../ml/ml-client.service';

@Controller('market')
export class MarketController {
  constructor(
    private readonly marketService: MarketService,
    private readonly mlClientService: MlClientService,
  ) {}

  @Post('refresh')
  async triggerRefresh() {
    return this.mlClientService.triggerRefresh();
  }

  @Post('refresh-index')
  async triggerIndexRefresh() {
    return this.mlClientService.triggerIndexRefresh();
  }

  @Get('companies')
  async getCompanies() {
    return this.marketService.getCompanies();
  }

  @Get('live')
  async getLiveData(@Query('symbols') symbols: string) {
    const symbolList = symbols ? symbols.split(',') : [];
    return this.marketService.getLiveData(symbolList);
  }

  @Get('ohlcv/:symbol')
  async getOHLCV(
    @Param('symbol') symbol: string,
    @Query('from') from: string,
    @Query('to') to: string,
  ) {
    const fromDate = new Date(from);
    const toDate = new Date(to);
    return this.marketService.getOHLCV(symbol, fromDate, toDate);
  }

  @Get('latest/:symbol')
  async getLatest(@Param('symbol') symbol: string) {
    return this.marketService.getLatestBySymbol(symbol);
  }

  @Get('all')
  async getAllLatest() {
    return this.marketService.getAllLatest();
  }

  @Get('overview')
  async getMarketOverview() {
    return this.marketService.getMarketOverview();
  }

  @Get('top-movers')
  async getTopMovers(@Query('limit') limit: string = '10') {
    return this.marketService.getTopMovers(parseInt(limit));
  }

  @Get('sectors')
  async getSectorPerformance() {
    return this.marketService.getSectorPerformance();
  }
}
