import { Entity, Column, PrimaryGeneratedColumn, CreateDateColumn, Index } from 'typeorm';

@Entity('trading_signals')
@Index(['symbol', 'signalDate'])
export class TradingSignal {
  @PrimaryGeneratedColumn()
  id: number;

  @Column({ length: 20 })
  symbol: string;

  @Column({ name: 'signal_date', type: 'date' })
  signalDate: Date;

  @Column({ name: 'signal_type', length: 20 })
  signalType: string; // BUY, BUY_SPECULATIVE, WAIT, SELL

  @Column({ type: 'decimal', precision: 5, scale: 2 })
  confidence: number;

  @Column({ name: 'risk_level', length: 20 })
  riskLevel: string; // LOW, MEDIUM, HIGH

  @Column({ name: 'time_horizon', length: 20 })
  timeHorizon: string; // SHORT, MEDIUM, LONG

  @Column({ name: 'entry_price', type: 'decimal', precision: 10, scale: 2 })
  entryPrice: number;

  @Column({ name: 'stop_loss', type: 'decimal', precision: 10, scale: 2 })
  stopLoss: number;

  @Column({ name: 'target_1', type: 'decimal', precision: 10, scale: 2 })
  target1: number;

  @Column({ name: 'target_2', type: 'decimal', precision: 10, scale: 2 })
  target2: number;

  @Column({ type: 'text' })
  reasoning: string;

  @Column({ name: 'score_breakdown', type: 'json', nullable: true })
  scoreBreakdown: object;

  @CreateDateColumn({ name: 'created_at' })
  createdAt: Date;
}
