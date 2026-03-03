"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (this && this.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};
var __param = (this && this.__param) || function (paramIndex, decorator) {
    return function (target, key) { decorator(target, key, paramIndex); }
};
var CircuitBreakerService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.CircuitBreakerService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
let CircuitBreakerService = CircuitBreakerService_1 = class CircuitBreakerService {
    dataSource;
    logger = new common_1.Logger(CircuitBreakerService_1.name);
    constructor(dataSource) {
        this.dataSource = dataSource;
    }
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
        }
        catch (error) {
            this.logger.error(`Error fetching circuit breakers: ${error.message}`);
            return {
                success: false,
                error: error.message
            };
        }
    }
    async getCircuitHistory(symbol, days = 30) {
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
        }
        catch (error) {
            this.logger.error(`Error fetching circuit history for ${symbol}: ${error.message}`);
            return {
                success: false,
                error: error.message
            };
        }
    }
    async getFrequentCircuitStocks(days = 30) {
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
        }
        catch (error) {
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
        }
        catch (error) {
            this.logger.error(`Error fetching circuit stats: ${error.message}`);
            return {
                success: false,
                error: error.message
            };
        }
    }
};
exports.CircuitBreakerService = CircuitBreakerService;
exports.CircuitBreakerService = CircuitBreakerService = CircuitBreakerService_1 = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectDataSource)()),
    __metadata("design:paramtypes", [typeorm_2.DataSource])
], CircuitBreakerService);
//# sourceMappingURL=circuit-breaker.service.js.map