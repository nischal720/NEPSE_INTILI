import { Repository } from 'typeorm';
import { TradingSignal } from './entities/trading-signal.entity';
import { SignalGeneratorService } from './signal-generator.service';
import { MlClientService } from '../ml/ml-client.service';
import { MarketService } from '../market/market.service';
import { FundamentalService } from '../fundamental/fundamental.service';
export declare class DecisionService {
    private signalsRepository;
    private signalGenerator;
    private mlClient;
    private marketService;
    private fundamentalService;
    constructor(signalsRepository: Repository<TradingSignal>, signalGenerator: SignalGeneratorService, mlClient: MlClientService, marketService: MarketService, fundamentalService: FundamentalService);
    analyzeStock(symbol: string): Promise<any>;
    getSignal(symbol: string): Promise<TradingSignal | null>;
    getTopSignals(type: string, minConfidence: number): Promise<TradingSignal[]>;
    getRecentSignals(limit?: number): Promise<TradingSignal[]>;
    getAllSignals(type?: string, minConfidence?: number, page?: number, limit?: number): Promise<{
        signals: TradingSignal[];
        total: number;
        page: number;
        totalPages: number;
    }>;
}
