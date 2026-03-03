import { Entity, Column, PrimaryGeneratedColumn, CreateDateColumn, Unique, Index } from 'typeorm';

@Entity('technical_indicators')
@Unique(['symbol', 'date'])
@Index(['symbol', 'date'])
export class TechnicalIndicator {
  @PrimaryGeneratedColumn('increment', { type: 'bigint' })
  id: number;

  @Column({ length: 20 })
  symbol: string;

  @Column({ type: 'date' })
  date: Date;

  @Column({ name: 'ema_20', type: 'decimal', precision: 10, scale: 2, nullable: true })
  ema20: number;

  @Column({ name: 'ema_50', type: 'decimal', precision: 10, scale: 2, nullable: true })
  ema50: number;

  @Column({ name: 'ema_200', type: 'decimal', precision: 10, scale: 2, nullable: true })
  ema200: number;

  @Column({ name: 'ema_slope', type: 'decimal', precision: 6, scale: 4, nullable: true })
  emaSlope: number;

  @Column({ name: 'rsi_14', type: 'decimal', precision: 6, scale: 2, nullable: true })
  rsi14: number;

  @Column({ type: 'decimal', precision: 10, scale: 4, nullable: true })
  macd: number;

  @Column({ name: 'macd_signal', type: 'decimal', precision: 10, scale: 4, nullable: true })
  macdSignal: number;

  @Column({ name: 'macd_histogram', type: 'decimal', precision: 10, scale: 4, nullable: true })
  macdHistogram: number;

  @Column({ type: 'decimal', precision: 10, scale: 2, nullable: true })
  atr: number;

  @Column({ name: 'volume_ratio', type: 'decimal', precision: 6, scale: 2, nullable: true })
  volumeRatio: number;

  @CreateDateColumn({ name: 'created_at' })
  createdAt: Date;
}
