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
Object.defineProperty(exports, "__esModule", { value: true });
exports.MarketController = void 0;
const common_1 = require("@nestjs/common");
const market_service_1 = require("./market.service");
const ml_client_service_1 = require("../ml/ml-client.service");
let MarketController = class MarketController {
    marketService;
    mlClientService;
    constructor(marketService, mlClientService) {
        this.marketService = marketService;
        this.mlClientService = mlClientService;
    }
    async triggerRefresh() {
        return this.mlClientService.triggerRefresh();
    }
    async triggerIndexRefresh() {
        return this.mlClientService.triggerIndexRefresh();
    }
    async getCompanies() {
        return this.marketService.getCompanies();
    }
    async getLiveData(symbols) {
        const symbolList = symbols ? symbols.split(',') : [];
        return this.marketService.getLiveData(symbolList);
    }
    async getOHLCV(symbol, from, to) {
        const fromDate = new Date(from);
        const toDate = new Date(to);
        return this.marketService.getOHLCV(symbol, fromDate, toDate);
    }
    async getLatest(symbol) {
        return this.marketService.getLatestBySymbol(symbol);
    }
    async getAllLatest() {
        return this.marketService.getAllLatest();
    }
    async getMarketOverview() {
        return this.marketService.getMarketOverview();
    }
    async getTopMovers(limit = '10') {
        return this.marketService.getTopMovers(parseInt(limit));
    }
    async getSectorPerformance() {
        return this.marketService.getSectorPerformance();
    }
};
exports.MarketController = MarketController;
__decorate([
    (0, common_1.Post)('refresh'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "triggerRefresh", null);
__decorate([
    (0, common_1.Post)('refresh-index'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "triggerIndexRefresh", null);
__decorate([
    (0, common_1.Get)('companies'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getCompanies", null);
__decorate([
    (0, common_1.Get)('live'),
    __param(0, (0, common_1.Query)('symbols')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getLiveData", null);
__decorate([
    (0, common_1.Get)('ohlcv/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __param(1, (0, common_1.Query)('from')),
    __param(2, (0, common_1.Query)('to')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, String, String]),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getOHLCV", null);
__decorate([
    (0, common_1.Get)('latest/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getLatest", null);
__decorate([
    (0, common_1.Get)('all'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getAllLatest", null);
__decorate([
    (0, common_1.Get)('overview'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getMarketOverview", null);
__decorate([
    (0, common_1.Get)('top-movers'),
    __param(0, (0, common_1.Query)('limit')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getTopMovers", null);
__decorate([
    (0, common_1.Get)('sectors'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], MarketController.prototype, "getSectorPerformance", null);
exports.MarketController = MarketController = __decorate([
    (0, common_1.Controller)('market'),
    __metadata("design:paramtypes", [market_service_1.MarketService,
        ml_client_service_1.MlClientService])
], MarketController);
//# sourceMappingURL=market.controller.js.map