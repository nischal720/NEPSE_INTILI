import { HttpService } from '@nestjs/axios';
import { DataSource } from 'typeorm';
export declare class PredictionsService {
    private readonly httpService;
    private dataSource;
    private readonly logger;
    private readonly mlServiceUrl;
    constructor(httpService: HttpService, dataSource: DataSource);
    getPricePredictions(symbol: string, horizon?: string): Promise<{
        success: boolean;
        symbol: string;
        predictions: any;
        message?: undefined;
        current_price?: undefined;
        note?: undefined;
    } | {
        success: boolean;
        message: string;
        symbol?: undefined;
        predictions?: undefined;
        current_price?: undefined;
        note?: undefined;
    } | {
        success: boolean;
        symbol: string;
        current_price: any;
        predictions: {
            '1d': {
                predicted_price: number;
                change_pct: number;
                confidence: number;
                method: string;
            };
            '3d': {
                predicted_price: number;
                change_pct: number;
                confidence: number;
                method: string;
            };
            '5d': {
                predicted_price: number;
                change_pct: number;
                confidence: number;
                method: string;
            };
        };
        note: string;
        message?: undefined;
    }>;
    getSupportResistanceLevels(symbol: string): Promise<any>;
    getSectorRotation(): Promise<{
        leaders: {
            sector: string;
            return_30d: number;
            trend: string;
        }[];
        laggards: {
            sector: string;
            return_30d: number;
            trend: string;
        }[];
    }>;
    getMarketSentiment(): Promise<{
        sentiment: string;
        confidence: number;
        price_change?: undefined;
        volume_change?: undefined;
        index_value?: undefined;
    } | {
        sentiment: string;
        price_change: number;
        volume_change: number;
        index_value: any;
        confidence?: undefined;
    }>;
    private calculateAvgChange;
    getTwoStagePrediction(symbol: string): Promise<{
        success: boolean;
        message: string;
        symbol: string;
        tradable?: undefined;
        decision?: undefined;
        direction?: undefined;
        confidence?: undefined;
        move_confidence?: undefined;
        direction_confidence?: undefined;
        reason?: undefined;
        model_version?: undefined;
        generated_at?: undefined;
        current_price?: undefined;
        lookforward_days?: undefined;
        error?: undefined;
    } | {
        success: boolean;
        symbol: string;
        tradable: boolean;
        decision: string;
        direction: any;
        confidence: number;
        move_confidence: any;
        direction_confidence: any;
        reason: any;
        model_version: any;
        generated_at: any;
        current_price: any;
        lookforward_days: any;
        message?: undefined;
        error?: undefined;
    } | {
        success: boolean;
        message: string;
        error: any;
        symbol?: undefined;
        tradable?: undefined;
        decision?: undefined;
        direction?: undefined;
        confidence?: undefined;
        move_confidence?: undefined;
        direction_confidence?: undefined;
        reason?: undefined;
        model_version?: undefined;
        generated_at?: undefined;
        current_price?: undefined;
        lookforward_days?: undefined;
    }>;
    getTradableSignals(limit?: number, direction?: 'UP' | 'DOWN'): Promise<{
        success: boolean;
        count: any;
        signals: any;
        message?: undefined;
        error?: undefined;
    } | {
        success: boolean;
        message: string;
        error: any;
        count?: undefined;
        signals?: undefined;
    }>;
    getHighConfidenceSignals(minConfidence?: number): Promise<{
        success: boolean;
        count: any;
        min_confidence: number;
        signals: any;
        message?: undefined;
        error?: undefined;
    } | {
        success: boolean;
        message: string;
        error: any;
        count?: undefined;
        min_confidence?: undefined;
        signals?: undefined;
    }>;
}
