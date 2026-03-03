interface RuleResult {
    action: string;
    reason: string | null;
    block: boolean;
}
export declare class RulesEngineService {
    evaluateRules(stockData: any, marketData: any): RuleResult;
    calculatePositionSize(accountRisk: number, entryPrice: number, stopLoss: number): number;
    calculateTargets(entryPrice: number, atr: number): {
        target1: number;
        target2: number;
    };
    calculateStopLoss(entryPrice: number, atr: number): number;
}
export {};
