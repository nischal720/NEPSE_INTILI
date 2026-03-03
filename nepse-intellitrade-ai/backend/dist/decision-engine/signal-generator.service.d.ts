import { Repository } from 'typeorm';
import { TradingSignal } from './entities/trading-signal.entity';
import { RulesEngineService } from './rules-engine.service';
import { ScoringService } from './scoring.service';
export declare class SignalGeneratorService {
    private signalsRepository;
    private rulesEngine;
    private scoringService;
    constructor(signalsRepository: Repository<TradingSignal>, rulesEngine: RulesEngineService, scoringService: ScoringService);
    generateSignal(symbol: string, analysisData: any): Promise<TradingSignal>;
    private createAvoidSignal;
    private generateReasoning;
    getLatestSignal(symbol: string): Promise<TradingSignal | null>;
    getSignalsByType(type: string, minConfidence?: number): Promise<TradingSignal[]>;
}
