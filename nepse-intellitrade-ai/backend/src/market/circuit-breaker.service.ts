import { Injectable, Logger } from '@nestjs/common';
import { InjectDataSource } from '@nestjs/typeorm';
import { DataSource } from 'typeorm';

@Injectable()
export class CircuitBreakerService {
  private readonly logger = new Logger(CircuitBreakerService.name);

  constructor(@InjectDataSource() private dataSource: DataSource) {}

  async getCurrentCircuitBreakers() {
    try {
      const query = `
        SELECT 
          ca.symbol,
          ca.price as current_price,
          ca.change_percent,
          ca.volume,
          ca.limit_type,
          c.name as company_name,
          c.sector
        FROM circuit_alerts ca
        JOIN company_info c ON ca.symbol = c.symbol
        WHERE ca.alert_date = (SELECT MAX(alert_date) FROM circuit_alerts)
        ORDER BY ABS(ca.change_percent) DESC
      `;

      const results = await this.dataSource.query(query);

      const categorized = {
        upper_circuit: results.filter(r => r.limit_type === 'UPPER_CIRCUIT'),
        lower_circuit: results.filter(r => r.limit_type === 'LOWER_CIRCUIT'),
        near_upper: results.filter(r => r.limit_type === 'NEAR_UPPER'),
        near_lower: results.filter(r => r.limit_type === 'NEAR_LOWER'),
        total: results.length
      };

      return {
        success: true,
        data: categorized,
        timestamp: new Date()
      };
    } catch (error) {
      this.logger.error(`Error fetching circuit breakers: ${error.message}`);
      return {
        success: false,
        error: error.message
      };
    }
  }

  async getCircuitHistory(symbol: string, days: number = 30) {
    try {
      const query = `
        SELECT * FROM circuit_alerts
        WHERE symbol = ?
        AND alert_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)
        ORDER BY alert_date DESC, alert_time DESC
      `;

      const results = await this.dataSource.query(query, [symbol, days]);

      return {
        success: true,
        symbol,
        circuits: results,
        count: results.length
      };
    } catch (error) {
      this.logger.error(`Error fetching circuit history for ${symbol}: ${error.message}`);
      return {
        success: false,
        error: error.message
      };
    }
  }

  async getFrequentCircuitStocks(days: number = 30) {
    try {
      const query = `
        SELECT 
          symbol,
          COUNT(*) as circuit_count,
          SUM(CASE WHEN limit_type IN ('UPPER_CIRCUIT', 'NEAR_UPPER') THEN 1 ELSE 0 END) as upper_count,
          SUM(CASE WHEN limit_type IN ('LOWER_CIRCUIT', 'NEAR_LOWER') THEN 1 ELSE 0 END) as lower_count,
          AVG(ABS(change_percent)) as avg_move_percent
        FROM circuit_alerts
        WHERE alert_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)
        GROUP BY symbol
        HAVING COUNT(*) >= 3
        ORDER BY circuit_count DESC
        LIMIT 20
      `;

      const results = await this.dataSource.query(query, [days]);

      return {
        success: true,
        frequent_movers: results
      };
    } catch (error) {
      this.logger.error(`Error fetching frequent circuits: ${error.message}`);
      return {
        success: false,
        error: error.message
      };
    }
  }

  async getCircuitStatistics() {
    try {
      const todayQuery = `
        SELECT 
          COUNT(DISTINCT CASE WHEN limit_type = 'UPPER_CIRCUIT' THEN symbol END) as upper_circuit_count,
          COUNT(DISTINCT CASE WHEN limit_type = 'LOWER_CIRCUIT' THEN symbol END) as lower_circuit_count,
          COUNT(DISTINCT CASE WHEN limit_type = 'NEAR_UPPER' THEN symbol END) as near_upper_count,
          COUNT(DISTINCT CASE WHEN limit_type = 'NEAR_LOWER' THEN symbol END) as near_lower_count
        FROM circuit_alerts
        WHERE alert_date = (SELECT MAX(alert_date) FROM circuit_alerts)
      `;

      const weekQuery = `
        SELECT 
          COUNT(*) as total_circuits_week,
          COUNT(DISTINCT symbol) as unique_stocks_week
        FROM circuit_alerts
        WHERE alert_date >= DATE_SUB((SELECT MAX(alert_date) FROM circuit_alerts), INTERVAL 7 DAY)
      `;

      const [todayStats] = await this.dataSource.query(todayQuery);
      const [weekStats] = await this.dataSource.query(weekQuery);

      return {
        success: true,
        today: todayStats,
        past_7_days: weekStats
      };
    } catch (error) {
      this.logger.error(`Error fetching circuit stats: ${error.message}`);
      return {
        success: false,
        error: error.message
      };
    }
  }
}
