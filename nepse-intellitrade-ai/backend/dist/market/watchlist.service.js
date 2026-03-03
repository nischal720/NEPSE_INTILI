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
var WatchlistService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.WatchlistService = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const typeorm_2 = require("typeorm");
let WatchlistService = WatchlistService_1 = class WatchlistService {
    dataSource;
    logger = new common_1.Logger(WatchlistService_1.name);
    constructor(dataSource) {
        this.dataSource = dataSource;
    }
    async getAll() {
        try {
            const query = `SELECT * FROM watchlists ORDER BY created_at DESC`;
            const data = await this.dataSource.query(query);
            return { success: true, data: data.map(w => ({ ...w, symbols: JSON.parse(w.symbols) })) };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
    async create(name, symbols) {
        try {
            const query = `INSERT INTO watchlists (name, symbols) VALUES (?, ?)`;
            await this.dataSource.query(query, [name, JSON.stringify(symbols)]);
            return { success: true };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
    async delete(id) {
        try {
            const query = `DELETE FROM watchlists WHERE id = ?`;
            await this.dataSource.query(query, [id]);
            return { success: true };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
    async addSymbol(id, symbol) {
        try {
            const [w] = await this.dataSource.query('SELECT symbols FROM watchlists WHERE id = ?', [id]);
            const symbols = JSON.parse(w.symbols);
            if (!symbols.includes(symbol)) {
                symbols.push(symbol);
                await this.dataSource.query('UPDATE watchlists SET symbols = ? WHERE id = ?', [JSON.stringify(symbols), id]);
            }
            return { success: true };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
    async removeSymbol(id, symbol) {
        try {
            const [w] = await this.dataSource.query('SELECT symbols FROM watchlists WHERE id = ?', [id]);
            let symbols = JSON.parse(w.symbols);
            symbols = symbols.filter(s => s !== symbol);
            await this.dataSource.query('UPDATE watchlists SET symbols = ? WHERE id = ?', [JSON.stringify(symbols), id]);
            return { success: true };
        }
        catch (error) {
            return { success: false, error: error.message };
        }
    }
};
exports.WatchlistService = WatchlistService;
exports.WatchlistService = WatchlistService = WatchlistService_1 = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, typeorm_1.InjectDataSource)()),
    __metadata("design:paramtypes", [typeorm_2.DataSource])
], WatchlistService);
//# sourceMappingURL=watchlist.service.js.map