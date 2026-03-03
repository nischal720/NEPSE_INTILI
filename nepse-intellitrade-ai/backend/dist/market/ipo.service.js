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
var IpoService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.IpoService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
let IpoService = IpoService_1 = class IpoService {
    dataSource;
    logger = new common_1.Logger(IpoService_1.name);
    constructor(dataSource) {
        this.dataSource = dataSource;
    }
    async getIpoListings(limit = 20) {
        try {
            const query = `
        SELECT * FROM ipo_listings 
        ORDER BY listing_date DESC 
        LIMIT ?
      `;
            const data = await this.dataSource.query(query, [limit]);
            return { success: true, data };
        }
        catch (error) {
            this.logger.error(`Error fetching IPO listings: ${error.message}`);
            return { success: false, error: error.message };
        }
    }
    async getUpcomingIpos() {
        try {
            const query = `
        SELECT *, COALESCE(sector, 'Capital Markets') as sector 
        FROM ipo_listings 
        WHERE listing_date IS NULL OR listing_date > CURDATE()
        ORDER BY COALESCE(ipo_open_date, created_at) DESC
      `;
            const data = await this.dataSource.query(query);
            return { success: true, data };
        }
        catch (error) {
            this.logger.error(`Error fetching upcoming IPOs: ${error.message}`);
            return { success: false, error: error.message };
        }
    }
    async getIpoPerformance(symbol) {
        try {
            const query = `
        SELECT * FROM ipo_listings WHERE symbol = ?
      `;
            const [listing] = await this.dataSource.query(query, [symbol]);
            return { success: true, data: listing };
        }
        catch (error) {
            this.logger.error(`Error fetching IPO performance for ${symbol}: ${error.message}`);
            return { success: false, error: error.message };
        }
    }
};
exports.IpoService = IpoService;
exports.IpoService = IpoService = IpoService_1 = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectDataSource)()),
    __metadata("design:paramtypes", [typeorm_2.DataSource])
], IpoService);
//# sourceMappingURL=ipo.service.js.map