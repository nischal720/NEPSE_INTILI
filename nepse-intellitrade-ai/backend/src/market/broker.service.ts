import { Injectable, Logger } from '@nestjs/common';
import { InjectDataSource } from '@nestjs/typeorm';
import { DataSource } from 'typeorm';

@Injectable()
export class BrokerService {
  private readonly logger = new Logger(BrokerService.name);

  constructor(@InjectDataSource() private dataSource: DataSource) {}

  async getTopMovers(days: number = 7) {
    try {
      const query = `
        SELECT 
            symbol,
            SUM(buy_quantity) as total_bought,
            SUM(sell_quantity) as total_sold,
            SUM(net_quantity) as net_position,
            COUNT(DISTINCT broker_id) as active_brokers
        FROM broker_activity
        WHERE trade_date >= DATE_SUB((SELECT COALESCE(MAX(trade_date), CURDATE()) FROM broker_activity), INTERVAL ? DAY)
        GROUP BY symbol
        HAVING ABS(net_position) > 0
        ORDER BY ABS(net_position) DESC
        LIMIT 1000
      `;
      const data = await this.dataSource.query(query, [days]);
      return { success: true, data };
    } catch (error) {
      this.logger.error(`Error fetching top broker movers: ${error.message}`);
      return { success: false, error: error.message };
    }
  }

  async getAnalysis(symbol: string, days: number = 10) {
    try {
      const query = `
        SELECT * FROM broker_activity
        WHERE symbol = ? AND trade_date >= DATE_SUB((SELECT COALESCE(MAX(trade_date), CURDATE()) FROM broker_activity), INTERVAL ? DAY)
        ORDER BY trade_date DESC, ABS(net_quantity) DESC
      `;
      const data = await this.dataSource.query(query, [symbol, days]);
      return { success: true, symbol, data };
    } catch (error) {
      this.logger.error(`Error analyzing brokers for ${symbol}: ${error.message}`);
      return { success: false, error: error.message };
    }
  }

  async getSmartMoneyHoldings() {
    try {
      const query = `
        SELECT 
            symbol,
            SUM(net_quantity) as smart_net_qty,
            SUM(net_value) as smart_net_value,
            COUNT(DISTINCT broker_id) as smart_broker_count
        FROM broker_activity
        WHERE broker_id IN ('1', '50', '58', '24', '42')
        AND trade_date >= DATE_SUB((SELECT COALESCE(MAX(trade_date), CURDATE()) FROM broker_activity), INTERVAL 30 DAY)
        GROUP BY symbol
        HAVING smart_net_qty > 0
        ORDER BY smart_net_value DESC
        LIMIT 1000
      `;
      const data = await this.dataSource.query(query);
      return { success: true, data };
    } catch (error) {
      this.logger.error(`Error fetching smart money holdings: ${error.message}`);
      return { success: false, error: error.message };
    }
  }

  async getBrokerActivity(days: number = 7) {
    try {
      const query = `
        SELECT 
            broker_id,
            SUM(buy_quantity + sell_quantity) as total_volume,
            SUM(buy_value + sell_value) as total_turnover,
            SUM(net_quantity) as net_position,
            COUNT(DISTINCT symbol) as traded_symbols
        FROM broker_activity
        WHERE trade_date >= DATE_SUB((SELECT COALESCE(MAX(trade_date), CURDATE()) FROM broker_activity), INTERVAL ? DAY)
        GROUP BY broker_id
        ORDER BY total_turnover DESC
        LIMIT 100
      `;
      const data = await this.dataSource.query(query, [days]);
      return { success: true, data };
    } catch (error) {
      this.logger.error(`Error fetching broker activity: ${error.message}`);
      return { success: false, error: error.message };
    }
  }

  async getBrokerTopInstruments(brokerId: string, days: number = 7) {
    try {
      const buyQuery = `
        SELECT 
            symbol,
            SUM(buy_quantity) as total_bought,
            SUM(net_quantity) as net_position,
            SUM(buy_value) as buy_turnover
        FROM broker_activity
        WHERE broker_id = ? AND trade_date >= DATE_SUB((SELECT COALESCE(MAX(trade_date), CURDATE()) FROM broker_activity), INTERVAL ? DAY)
        GROUP BY symbol
        HAVING net_position > 0
        ORDER BY net_position DESC
        LIMIT 10
      `;

      const sellQuery = `
        SELECT 
            symbol,
            SUM(sell_quantity) as total_sold,
            SUM(net_quantity) as net_position,
            SUM(sell_value) as sell_turnover
        FROM broker_activity
        WHERE broker_id = ? AND trade_date >= DATE_SUB((SELECT COALESCE(MAX(trade_date), CURDATE()) FROM broker_activity), INTERVAL ? DAY)
        GROUP BY symbol
        HAVING net_position < 0
        ORDER BY ABS(net_position) DESC
        LIMIT 10
      `;

      const [buys, sells] = await Promise.all([
        this.dataSource.query(buyQuery, [brokerId, days]),
        this.dataSource.query(sellQuery, [brokerId, days])
      ]);

      return { success: true, brokerId, buys, sells };
    } catch (error) {
      this.logger.error(`Error fetching top instruments for broker ${brokerId}: ${error.message}`);
      return { success: false, error: error.message };
    }
  }
}
