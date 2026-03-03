import { Repository } from 'typeorm';
import { Fundamental } from './entities/fundamental.entity';
export declare class FundamentalService {
    private fundamentalRepository;
    constructor(fundamentalRepository: Repository<Fundamental>);
    getLatestBySymbol(symbol: string): Promise<Fundamental | null>;
}
