import { Repository } from 'typeorm';
import { MarketData } from './entities/market-data.entity';
import { TechnicalIndicator } from './entities/technical-indicator.entity';
import { CompanyInfo } from './entities/company-info.entity';
export declare class MarketService {
    private marketDataRepository;
    private indicatorRepository;
    private companyInfoRepository;
    constructor(marketDataRepository: Repository<MarketData>, indicatorRepository: Repository<TechnicalIndicator>, companyInfoRepository: Repository<CompanyInfo>);
    getCompanies(): Promise<CompanyInfo[]>;
    getLiveData(symbols: string[]): Promise<MarketData[]>;
    getOHLCV(symbol: string, from: Date, to: Date): Promise<MarketData[]>;
    getLatestBySymbol(symbol: string): Promise<MarketData | null>;
    getAllLatest(): Promise<any>;
    getLatestIndicators(symbol: string): Promise<TechnicalIndicator | null>;
    getMarketOverview(): Promise<{
        index: any;
        breadth: any;
    }>;
    getTopMovers(limit?: number): Promise<{
        gainers: any;
        losers: any;
        volumeLeaders: any;
    }>;
    getSectorPerformance(): Promise<any>;
}
