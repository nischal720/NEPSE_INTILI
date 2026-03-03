import { Entity, Column, PrimaryGeneratedColumn, CreateDateColumn, Unique, Index } from 'typeorm';

@Entity('floorsheet_intelligence')
@Unique(['symbol', 'date'])
@Index(['symbol', 'date'])
export class FloorsheetIntelligence {
  @PrimaryGeneratedColumn('increment', { type: 'bigint' })
  id: number;

  @Column({ length: 20 })
  symbol: string;

  @Column({ type: 'date' })
  date: Date;

  @Column({ name: 'accumulation_score', type: 'decimal', precision: 5, scale: 2, nullable: true })
  accumulationScore: number;

  @Column({ name: 'broker_concentration', type: 'decimal', precision: 5, scale: 2, nullable: true })
  brokerConcentration: number;

  @Column({ name: 'smart_money_signal', length: 20, nullable: true })
  smartMoneySignal: string;

  @Column({ name: 'top_buyer_broker', length: 10, nullable: true })
  topBuyerBroker: string;

  @Column({ name: 'top_seller_broker', length: 10, nullable: true })
  topSellerBroker: string;

  @Column({ name: 'top_buyer_quantity', type: 'bigint', nullable: true })
  topBuyerQuantity: number;

  @Column({ name: 'top_seller_quantity', type: 'bigint', nullable: true })
  topSellerQuantity: number;

  @CreateDateColumn({ name: 'created_at' })
  createdAt: Date;
}
