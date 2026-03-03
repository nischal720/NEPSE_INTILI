import { CircuitBreakerService } from './circuit-breaker.service';
export declare class CircuitBreakerController {
    private readonly circuitService;
    constructor(circuitService: CircuitBreakerService);
    getCurrentCircuits(): Promise<{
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
    getSymbolHistory(symbol: string, days?: string): Promise<{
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
    getFrequentCircuits(days?: string): Promise<{
        success: boolean;
        frequent_movers: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        frequent_movers?: undefined;
    }>;
    getCircuitStats(): Promise<{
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
