import { DecisionService } from './decision.service';
export declare class DecisionController {
    private readonly decisionService;
    constructor(decisionService: DecisionService);
    analyzeStock(symbol: string): Promise<any>;
    getAllSignals(type?: string, minConfidence?: string, page?: string, limit?: string): Promise<{
        signals: import("./entities/trading-signal.entity").TradingSignal[];
        total: number;
        page: number;
        totalPages: number;
    }>;
    getRecentSignals(limit?: string): Promise<import("./entities/trading-signal.entity").TradingSignal[]>;
    getTopSignals(type?: string, minConfidence?: number): Promise<import("./entities/trading-signal.entity").TradingSignal[]>;
    getSignal(symbol: string): Promise<import("./entities/trading-signal.entity").TradingSignal | null>;
}
