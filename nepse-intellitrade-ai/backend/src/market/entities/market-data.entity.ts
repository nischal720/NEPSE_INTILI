import { Entity, Column, PrimaryGeneratedColumn, CreateDateColumn, Unique, Index } from 'typeorm';

@Entity('market_data')
@Unique(['symbol', 'date'])
@Index(['symbol', 'date'])
export class MarketData {
  @PrimaryGeneratedColumn('increment', { type: 'bigint' })
  id: number;

  @Column({ length: 20 })
  symbol: string;

  @Column({ type: 'date' })
  date: Date;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  open: number;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  high: number;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  low: number;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  close: number;

  @Column({ type: 'bigint', nullable: true })
  volume: number;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  ltp: number;

  @Column({ name: 'change_percent', type: 'decimal', precision: 6, scale: 2, nullable: true })
  changePercent: number;

  @Column({ nullable: true })
  transactions: number;

  @CreateDateColumn({ name: 'created_at' })
  createdAt: Date;
}
