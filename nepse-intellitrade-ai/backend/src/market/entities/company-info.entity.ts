import { Entity, Column, PrimaryColumn } from 'typeorm';

@Entity('company_info')
export class CompanyInfo {
  @PrimaryColumn()
  symbol: string;

  @Column()
  name: string;

  @Column()
  sector: string;
}
