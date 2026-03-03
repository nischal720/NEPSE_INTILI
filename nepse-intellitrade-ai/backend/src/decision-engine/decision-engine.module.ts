import { Module } from '@nestjs/common';
import { HttpModule } from '@nestjs/axios';
import { TypeOrmModule } from '@nestjs/typeorm';
import { DecisionService } from './decision.service';
import { DecisionController } from './decision.controller';
import { RulesEngineService } from './rules-engine.service';
import { ScoringService } from './scoring.service';
import { SignalGeneratorService } from './signal-generator.service';
import { TradingSignal } from './entities/trading-signal.entity';
import { FloorsheetIntelligence } from './entities/floorsheet-intelligence.entity';
import { MarketModule } from '../market/market.module';
import { MlModule } from '../ml/ml.module';
import { FundamentalModule } from '../fundamental/fundamental.module';

@Module({
  imports: [
    TypeOrmModule.forFeature([TradingSignal, FloorsheetIntelligence]),
    HttpModule,
    MarketModule,
    MlModule,
    FundamentalModule,
  ],
  controllers: [DecisionController],
  providers: [
    DecisionService,
    RulesEngineService,
    ScoringService,
    SignalGeneratorService,
  ],
  exports: [DecisionService],
})
export class DecisionEngineModule {}
