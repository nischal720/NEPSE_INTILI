import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { MarketService } from './market.service';
import { MarketController } from './market.controller';
import { CircuitBreakerController } from './circuit-breaker.controller';
import { CircuitBreakerService } from './circuit-breaker.service';
import { IpoController } from './ipo.controller';
import { IpoService } from './ipo.service';
import { BrokerController } from './broker.controller';
import { BrokerService } from './broker.service';
import { WatchlistController } from './watchlist.controller';
import { WatchlistService } from './watchlist.service';
import { CorporateController } from './corporate.controller';
import { CorporateService } from './corporate.service';
import { SentimentController } from './sentiment.controller';
import { SentimentService } from './sentiment.service';
import { MarketData } from './entities/market-data.entity';
import { TechnicalIndicator } from './entities/technical-indicator.entity';
import { CompanyInfo } from './entities/company-info.entity';
import { MlModule } from '../ml/ml.module';

@Module({
  imports: [
    TypeOrmModule.forFeature([MarketData, TechnicalIndicator, CompanyInfo]),
    MlModule
  ],
  controllers: [
    MarketController, 
    CircuitBreakerController, 
    IpoController, 
    BrokerController, 
    WatchlistController,
    CorporateController,
    SentimentController
  ],
  providers: [
    MarketService, 
    CircuitBreakerService, 
    IpoService, 
    BrokerService, 
    WatchlistService,
    CorporateService,
    SentimentService
  ],
  exports: [
    MarketService, 
    CircuitBreakerService, 
    IpoService, 
    BrokerService, 
    WatchlistService,
    CorporateService,
    SentimentService
  ],
})
export class MarketModule {}
