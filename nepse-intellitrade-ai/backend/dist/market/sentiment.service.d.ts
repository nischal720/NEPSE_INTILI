import { DataSource } from 'typeorm';
export declare class SentimentService {
    private dataSource;
    private readonly logger;
    constructor(dataSource: DataSource);
    getLatestNews(limit?: number): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getSymbolSentiment(symbol: string): Promise<any>;
    getMarketOverview(): Promise<any>;
}
