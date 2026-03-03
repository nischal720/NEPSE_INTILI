import { BrokerService } from './broker.service';
export declare class BrokerController {
    private readonly brokerService;
    constructor(brokerService: BrokerService);
    getTopMovers(days?: string): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getBrokerAnalysis(symbol: string, days?: string): Promise<{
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
    getSmartMoneyActivity(): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getBrokerActivity(days?: string): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getBrokerTopInstruments(brokerId: string, days?: string): Promise<{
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
