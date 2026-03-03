import { Controller, Get, Param, Query } from '@nestjs/common';
import { CorporateService } from './corporate.service';

@Controller('market/corporate')
export class CorporateController {
  constructor(private readonly corporateService: CorporateService) {}

  @Get('actions')
  async getActions(@Query('type') type?: string) {
    return this.corporateService.getActions(type);
  }

  @Get('book-closure')
  async getUpcomingBookClosure() {
    return this.corporateService.getUpcomingBookClosures();
  }

  @Get('symbol/:symbol')
  async getSymbolActions(@Param('symbol') symbol: string) {
    return this.corporateService.getActionsBySymbol(symbol);
  }
}
