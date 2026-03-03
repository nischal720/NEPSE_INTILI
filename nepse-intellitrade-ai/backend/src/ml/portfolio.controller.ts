import { Controller, Get, Post, Body, Param, Query } from '@nestjs/common';
import { PortfolioService } from './portfolio.service';

@Controller('ml/portfolio')
export class PortfolioController {
  constructor(private readonly portfolioService: PortfolioService) {}

  @Post('optimize')
  async optimizePortfolio(
    @Body() body: { symbols: string[]; strategy?: string; constraints?: any }
  ) {
    const { symbols, strategy = 'sharpe', constraints } = body;
    
    return this.portfolioService.optimizePortfolio(symbols, strategy, constraints);
  }

  @Get('recommendations')
  async getRecommendations(@Query('sector') sector?: string) {
    return this.portfolioService.getPreBuiltPortfolios(sector);
  }

  @Get('sector-allocation/:sector')
  async getSectorAllocation(@Param('sector') sector: string) {
    return this.portfolioService.getSectorAllocation(sector);
  }
}
