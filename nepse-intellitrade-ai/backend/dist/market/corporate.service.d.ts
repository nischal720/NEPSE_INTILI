import { DataSource } from 'typeorm';
export declare class CorporateService {
    private dataSource;
    private readonly logger;
    constructor(dataSource: DataSource);
    getActions(type?: string): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getUpcomingBookClosures(): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getActionsBySymbol(symbol: string): Promise<{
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
}
