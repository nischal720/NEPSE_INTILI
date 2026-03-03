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
var CorporateService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.CorporateService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
let CorporateService = CorporateService_1 = class CorporateService {
    dataSource;
    logger = new common_1.Logger(CorporateService_1.name);
    constructor(dataSource) {
        this.dataSource = dataSource;
    }
    async getActions(type) {
        try {
            let query = `SELECT * FROM corporate_actions`;
            const params = [];
            if (type) {
                query += ` WHERE action_type = ?`;
                params.push(type);
            }
            query += ` ORDER BY announcement_date DESC LIMIT 50`;
            const data = await this.dataSource.query(query, params);
            return { success: true, data };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
    async getUpcomingBookClosures() {
        try {
            const query = `
        SELECT * FROM corporate_actions 
        WHERE book_closure_date >= CURDATE()
        ORDER BY book_closure_date ASC
      `;
            const data = await this.dataSource.query(query);
            return { success: true, data };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
    async getActionsBySymbol(symbol) {
        try {
            const query = `SELECT * FROM corporate_actions WHERE symbol = ? ORDER BY announcement_date DESC`;
            const data = await this.dataSource.query(query, [symbol]);
            return { success: true, symbol, data };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
};
exports.CorporateService = CorporateService;
exports.CorporateService = CorporateService = CorporateService_1 = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectDataSource)()),
    __metadata("design:paramtypes", [typeorm_2.DataSource])
], CorporateService);
//# sourceMappingURL=corporate.service.js.map