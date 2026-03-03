import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
export declare class MlClientService {
    private readonly httpService;
    private readonly configService;
    private readonly logger;
    private readonly mlServiceUrl;
    constructor(httpService: HttpService, configService: ConfigService);
    predictTrend(symbol: string): Promise<any>;
    predictPriceRange(symbol: string): Promise<any>;
    predictSmartMoney(symbol: string): Promise<any>;
    getModelStatus(): Promise<any>;
    triggerRefresh(): Promise<any>;
    triggerIndexRefresh(): Promise<any>;
}
