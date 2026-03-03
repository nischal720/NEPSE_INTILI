import { PortfolioService } from './portfolio.service';
export declare class PortfolioController {
    private readonly portfolioService;
    constructor(portfolioService: PortfolioService);
    optimizePortfolio(body: {
        symbols: string[];
        strategy?: string;
        constraints?: any;
    }): Promise<{
        success: boolean;
        data: any;
    }>;
    getRecommendations(sector?: string): Promise<{
        name: string;
        sector: string;
        symbols: string[];
        strategy: string;
        description: string;
    }[]>;
    getSectorAllocation(sector: string): Promise<{
        sector: string;
        total_market_cap: number;
        top_stocks: {
            symbol: string;
            weight: number;
            market_cap: number;
        }[];
    }>;
}
