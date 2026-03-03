import { DataSource } from 'typeorm';
export declare class BrokerService {
    private dataSource;
    private readonly logger;
    constructor(dataSource: DataSource);
    getTopMovers(days?: number): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getAnalysis(symbol: string, days?: number): Promise<{
        success: boolean;
        symbol: string;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        symbol?: undefined;
        data?: undefined;
    }>;
    getSmartMoneyHoldings(): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getBrokerActivity(days?: number): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getBrokerTopInstruments(brokerId: string, days?: number): Promise<{
        success: boolean;
        brokerId: string;
        buys: any;
        sells: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        brokerId?: undefined;
        buys?: undefined;
        sells?: undefined;
    }>;
}
