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
exports.BrokerController = void 0;
const common_1 = require("@nestjs/common");
const broker_service_1 = require("./broker.service");
let BrokerController = class BrokerController {
    brokerService;
    constructor(brokerService) {
        this.brokerService = brokerService;
    }
    async getTopMovers(days) {
        return this.brokerService.getTopMovers(days ? Number(days) : 7);
    }
    async getBrokerAnalysis(symbol, days) {
        return this.brokerService.getAnalysis(symbol, days ? Number(days) : 10);
    }
    async getSmartMoneyActivity() {
        return this.brokerService.getSmartMoneyHoldings();
    }
    async getBrokerActivity(days) {
        return this.brokerService.getBrokerActivity(days ? Number(days) : 7);
    }
    async getBrokerTopInstruments(brokerId, days) {
        return this.brokerService.getBrokerTopInstruments(brokerId, days ? Number(days) : 7);
    }
};
exports.BrokerController = BrokerController;
__decorate([
    (0, common_1.Get)('top-movers'),
    __param(0, (0, common_1.Query)('days')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], BrokerController.prototype, "getTopMovers", null);
__decorate([
    (0, common_1.Get)('analysis/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __param(1, (0, common_1.Query)('days')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, String]),
    __metadata("design:returntype", Promise)
], BrokerController.prototype, "getBrokerAnalysis", null);
__decorate([
    (0, common_1.Get)('smart-money'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], BrokerController.prototype, "getSmartMoneyActivity", null);
__decorate([
    (0, common_1.Get)('activity'),
    __param(0, (0, common_1.Query)('days')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], BrokerController.prototype, "getBrokerActivity", null);
__decorate([
    (0, common_1.Get)('top-instruments/:brokerId'),
    __param(0, (0, common_1.Param)('brokerId')),
    __param(1, (0, common_1.Query)('days')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, String]),
    __metadata("design:returntype", Promise)
], BrokerController.prototype, "getBrokerTopInstruments", null);
exports.BrokerController = BrokerController = __decorate([
    (0, common_1.Controller)('market/brokers'),
    __metadata("design:paramtypes", [broker_service_1.BrokerService])
], BrokerController);
//# sourceMappingURL=broker.controller.js.map