import { Module } from '@nestjs/common';
import { HttpModule } from '@nestjs/axios';
import { PortfolioController } from './portfolio.controller';
import { PortfolioService } from './portfolio.service';
import { PredictionsController } from './predictions.controller';
import { PredictionsService } from './predictions.service';
import { MlClientService } from './ml-client.service';

@Module({
  imports: [HttpModule],
  controllers: [PortfolioController, PredictionsController],
  providers: [PortfolioService, PredictionsService, MlClientService],
  exports: [PortfolioService, PredictionsService, MlClientService],
})
export class MlModule {}
