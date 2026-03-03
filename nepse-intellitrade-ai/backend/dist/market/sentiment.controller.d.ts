import { SentimentService } from './sentiment.service';
export declare class SentimentController {
    private readonly sentimentService;
    constructor(sentimentService: SentimentService);
    getLatestNews(limit?: string): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getSymbolSentiment(symbol: string): Promise<any>;
    getMarketSentiment(): Promise<any>;
}
