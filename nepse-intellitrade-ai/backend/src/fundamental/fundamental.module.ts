import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { Fundamental } from './entities/fundamental.entity';
import { FundamentalService } from './fundamental.service';

@Module({
  imports: [TypeOrmModule.forFeature([Fundamental])],
  providers: [FundamentalService],
  exports: [FundamentalService],
})
export class FundamentalModule {}
