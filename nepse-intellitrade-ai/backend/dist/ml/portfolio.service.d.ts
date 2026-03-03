import { HttpService } from '@nestjs/axios';
export declare class PortfolioService {
    private readonly httpService;
    private readonly logger;
    private readonly mlServiceUrl;
    constructor(httpService: HttpService);
    optimizePortfolio(symbols: string[], strategy: string, constraints: any): Promise<{
        success: boolean;
        data: any;
    }>;
    getPreBuiltPortfolios(sector?: string): Promise<{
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
