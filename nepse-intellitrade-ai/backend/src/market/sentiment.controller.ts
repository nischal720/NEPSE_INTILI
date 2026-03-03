import { Controller, Get, Param, Query } from '@nestjs/common';
import { SentimentService } from './sentiment.service';

@Controller('market/sentiment')
export class SentimentController {
  constructor(private readonly sentimentService: SentimentService) {}

  @Get('latest')
  async getLatestNews(@Query('limit') limit?: string) {
    return this.sentimentService.getLatestNews(limit ? Number(limit) : 10);
  }

  @Get('symbol/:symbol')
  async getSymbolSentiment(@Param('symbol') symbol: string) {
    return this.sentimentService.getSymbolSentiment(symbol);
  }

  @Get('overview')
  async getMarketSentiment() {
    return this.sentimentService.getMarketOverview();
  }
}
