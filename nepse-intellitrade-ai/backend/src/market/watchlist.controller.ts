import { Controller, Get, Post, Body, Param, Query, Delete } from '@nestjs/common';
import { WatchlistService } from './watchlist.service';

@Controller('market/watchlist')
export class WatchlistController {
  constructor(private readonly watchlistService: WatchlistService) {}

  @Get()
  async getWatchlists() {
    return this.watchlistService.getAll();
  }

  @Post()
  async createWatchlist(@Body() data: { name: string, symbols: string[] }) {
    return this.watchlistService.create(data.name, data.symbols);
  }

  @Delete(':id')
  async deleteWatchlist(@Param('id') id: number) {
    return this.watchlistService.delete(id);
  }

  @Post(':id/add')
  async addSymbol(@Param('id') id: number, @Body('symbol') symbol: string) {
    return this.watchlistService.addSymbol(id, symbol);
  }

  @Post(':id/remove')
  async removeSymbol(@Param('id') id: number, @Body('symbol') symbol: string) {
    return this.watchlistService.removeSymbol(id, symbol);
  }
}
