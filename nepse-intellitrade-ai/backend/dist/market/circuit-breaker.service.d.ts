import { DataSource } from 'typeorm';
export declare class CircuitBreakerService {
    private dataSource;
    private readonly logger;
    constructor(dataSource: DataSource);
    getCurrentCircuitBreakers(): Promise<{
        success: boolean;
        data: {
            upper_circuit: any;
            lower_circuit: any;
            near_upper: any;
            near_lower: any;
            total: any;
        };
        timestamp: Date;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
        timestamp?: undefined;
    }>;
    getCircuitHistory(symbol: string, days?: number): Promise<{
        success: boolean;
        symbol: string;
        circuits: any;
        count: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        symbol?: undefined;
        circuits?: undefined;
        count?: undefined;
    }>;
    getFrequentCircuitStocks(days?: number): Promise<{
        success: boolean;
        frequent_movers: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        frequent_movers?: undefined;
    }>;
    getCircuitStatistics(): Promise<{
        success: boolean;
        today: any;
        past_7_days: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        today?: undefined;
        past_7_days?: undefined;
    }>;
}
