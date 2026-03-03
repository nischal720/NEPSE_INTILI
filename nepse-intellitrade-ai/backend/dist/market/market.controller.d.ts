import { MarketService } from './market.service';
import { MlClientService } from '../ml/ml-client.service';
export declare class MarketController {
    private readonly marketService;
    private readonly mlClientService;
    constructor(marketService: MarketService, mlClientService: MlClientService);
    triggerRefresh(): Promise<any>;
    triggerIndexRefresh(): Promise<any>;
    getCompanies(): Promise<import("./entities/company-info.entity").CompanyInfo[]>;
    getLiveData(symbols: string): Promise<import("./entities/market-data.entity").MarketData[]>;
    getOHLCV(symbol: string, from: string, to: string): Promise<import("./entities/market-data.entity").MarketData[]>;
    getLatest(symbol: string): Promise<import("./entities/market-data.entity").MarketData | null>;
    getAllLatest(): Promise<any>;
    getMarketOverview(): Promise<{
        index: any;
        breadth: any;
    }>;
    getTopMovers(limit?: string): Promise<{
        gainers: any;
        losers: any;
        volumeLeaders: any;
    }>;
    getSectorPerformance(): Promise<any>;
}
