import { Injectable, Logger } from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { firstValueFrom } from 'rxjs';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';

@Injectable()
export class PortfolioService {
  private readonly logger = new Logger(PortfolioService.name);
  private readonly mlServiceUrl = process.env.ML_SERVICE_URL || 'http://localhost:8001';

  constructor(
    private readonly httpService: HttpService,
  ) {}

  async optimizePortfolio(symbols: string[], strategy: string, constraints: any) {
    try {
      // Call Python ML service for optimization
      const response = await firstValueFrom(
        this.httpService.post(`${this.mlServiceUrl}/portfolio/optimize`, {
          symbols,
          strategy,
          constraints
        })
      );

      return {
        success: true,
        data: response.data
      };
    } catch (error) {
      this.logger.error(`Portfolio optimization error: ${error.message}`);
      
      // Fallback: equal weight portfolio
      const equalWeight = 100 / symbols.length;
      const allocation = {};
      symbols.forEach(symbol => {
        allocation[symbol] = parseFloat(equalWeight.toFixed(2));
      });

      return {
        success: true,
        data: {
          strategy: 'EQUAL_WEIGHT',
          allocation,
          expected_return: 0,
          expected_volatility: 0,
          sharpe_ratio: 0,
          note: 'ML service unavailable, using equal weight allocation'
        }
      };
    }
  }

  async getPreBuiltPortfolios(sector?: string) {
    // Return pre-built portfolio recommendations
    const portfolios = [
      {
        name: 'Banking Sector - Growth',
        sector: 'Commercial Banks',
        symbols: ['NICA', 'NIFRA', 'PRVU', 'KBL'],
        strategy: 'sharpe',
        description: 'High growth potential banking stocks'
      },
      {
        name: 'Hydropower - Stable Income',
        sector: 'Hydro Power',
        symbols: ['HIDCL', 'CHCL', 'NHPC'],
        strategy: 'min_variance',
        description: 'Low volatility hydropower portfolio'
      },
      {
        name: 'Diversified - Balanced',
        sector: 'Multi-Sector',
        symbols: ['NICA', 'HIDCL', 'NLIC', 'NTC'],
        strategy: 'risk_parity',
        description: 'Balanced portfolio across sectors'
      }
    ];

    if (sector) {
      return portfolios.filter(p => p.sector === sector);
    }

    return portfolios;
  }

  async getSectorAllocation(sector: string) {
    // Get top stocks in a sector with suggested allocation
    return {
      sector,
      total_market_cap: 0,
      top_stocks: [
        { symbol: 'NICA', weight: 30, market_cap: 0 },
        { symbol: 'NIFRA', weight: 25, market_cap: 0 },
        { symbol: 'PRVU', weight: 20, market_cap: 0 },
      ]
    };
  }
}
