interface ScoreComponents {
    trendScore: number;
    volumeScore: number;
    floorsheetScore: number;
    marketContextScore: number;
    fundamentalPenalty: number;
}
export declare class ScoringService {
    calculateWeightedScore(components: ScoreComponents): number;
    classifySignal(score: number): {
        type: string;
        riskLevel: string;
        timeHorizon: string;
    };
    calculateTrendScore(mlPrediction: any): number;
    calculateVolumeScore(volumeRatio: number): number;
    calculateFloorsheetScore(accumulationScore: number, concentration: number): number;
    calculateMarketContextScore(marketTrend: string, sectorStrength: number): number;
    calculateFundamentalPenalty(fundamentals: any): number;
}
export {};
