import { Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { Fundamental } from './entities/fundamental.entity';

@Injectable()
export class FundamentalService {
  constructor(
    @InjectRepository(Fundamental)
    private fundamentalRepository: Repository<Fundamental>,
  ) {}

  async getLatestBySymbol(symbol: string) {
    return this.fundamentalRepository.findOne({
      where: { symbol },
      order: { fiscalYear: 'DESC' },
    });
  }
}
