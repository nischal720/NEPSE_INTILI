import { Controller, Get, Param, Query } from '@nestjs/common';
import { IpoService } from './ipo.service';

@Controller('market/ipo')
export class IpoController {
  constructor(private readonly ipoService: IpoService) {}

  @Get('listings')
  async getIpoListings(@Query('limit') limit?: string) {
    return this.ipoService.getIpoListings(limit ? Number(limit) : 20);
  }

  @Get('upcoming')
  async getUpcomingIpos() {
    return this.ipoService.getUpcomingIpos();
  }

  @Get('stats/:symbol')
  async getIpoStats(@Param('symbol') symbol: string) {
    return this.ipoService.getIpoPerformance(symbol);
  }
}
