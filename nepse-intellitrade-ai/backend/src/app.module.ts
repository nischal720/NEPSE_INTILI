import { Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { TypeOrmModule } from '@nestjs/typeorm';
import { AppController } from './app.controller';
import { AppService } from './app.service';

// Import modules
import { AuthModule } from './auth/auth.module';
import { MarketModule } from './market/market.module';
import { FloorsheetModule } from './floorsheet/floorsheet.module';
import { FundamentalModule } from './fundamental/fundamental.module';
import { DecisionEngineModule } from './decision-engine/decision-engine.module';
import { MlModule } from './ml/ml.module';
import { AlertsModule } from './alerts/alerts.module';
import { WebsocketModule } from './websocket/websocket.module';
import { ScraperModule } from './scraper/scraper.module';

@Module({
  imports: [
    // Configuration
    ConfigModule.forRoot({
      isGlobal: true,
      envFilePath: '.env',
    }),

    // Database
    TypeOrmModule.forRootAsync({
      imports: [ConfigModule],
      useFactory: (configService: ConfigService) => ({
        type: 'mysql',
        host: configService.get('DATABASE_HOST'),
        port: +configService.get('DATABASE_PORT'),
        username: configService.get('DATABASE_USER'),
        password: configService.get('DATABASE_PASSWORD'),
        database: configService.get('DATABASE_NAME'),
        autoLoadEntities: true,
        synchronize: false, // Set to false in production
      }),
      inject: [ConfigService],
    }),

    // Feature modules
    AuthModule,
    MarketModule,
    FloorsheetModule,
    FundamentalModule,
    DecisionEngineModule,
    MlModule,
    AlertsModule,
    WebsocketModule,
    ScraperModule,
  ],
  controllers: [AppController],
  providers: [AppService],
})
export class AppModule {}
