export declare class TradingSignal {
    id: number;
    symbol: string;
    signalDate: Date;
    signalType: string;
    confidence: number;
    riskLevel: string;
    timeHorizon: string;
    entryPrice: number;
    stopLoss: number;
    target1: number;
    target2: number;
    reasoning: string;
    scoreBreakdown: object;
    createdAt: Date;
}
