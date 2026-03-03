import { CorporateService } from './corporate.service';
export declare class CorporateController {
    private readonly corporateService;
    constructor(corporateService: CorporateService);
    getActions(type?: string): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getUpcomingBookClosure(): Promise<{
        success: boolean;
        data: any;
        error?: undefined;
    } | {
        success: boolean;
        error: any;
        data?: undefined;
    }>;
    getSymbolActions(symbol: string): Promise<{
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
