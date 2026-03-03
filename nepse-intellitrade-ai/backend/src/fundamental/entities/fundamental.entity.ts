import { Entity, Column, PrimaryGeneratedColumn, Unique, Index, UpdateDateColumn } from 'typeorm';

@Entity('fundamentals')
@Unique(['symbol', 'fiscalYear'])
@Index(['symbol'])
export class Fundamental {
  @PrimaryGeneratedColumn('increment', { type: 'bigint' })
  id: number;

  @Column({ length: 20 })
  symbol: string;

  @Column({ name: 'fiscal_year', length: 10 })
  fiscalYear: string;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  eps: number;

  @Column({ type: 'decimal', precision: 6, scale: 2, nullable: true })
  roe: number;

  @Column({ type: 'decimal', precision: 6, scale: 2, nullable: true })
  roa: number;

  @Column({ name: 'pb_ratio', type: 'decimal', precision: 6, scale: 2, nullable: true })
  pbRatio: number;

  @Column({ name: 'pe_ratio', type: 'decimal', precision: 6, scale: 2, nullable: true })
  peRatio: number;

  @Column({ name: 'net_worth', type: 'decimal', precision: 15, scale: 2, nullable: true })
  netWorth: number;

  @Column({ name: 'paid_up_capital', type: 'decimal', precision: 15, scale: 2, nullable: true })
  paidUpCapital: number;

  @Column({ name: 'dividend_percent', type: 'decimal', precision: 6, scale: 2, nullable: true })
  dividendPercent: number;

  @Column({ name: 'book_value', type: 'decimal', precision: 10, scale: 2, nullable: true })
  bookValue: number;

  @UpdateDateColumn({ name: 'updated_at' })
  updatedAt: Date;
}
