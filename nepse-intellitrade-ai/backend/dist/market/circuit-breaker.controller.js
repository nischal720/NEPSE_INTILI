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
exports.CircuitBreakerController = void 0;
const common_1 = require("@nestjs/common");
const circuit_breaker_service_1 = require("./circuit-breaker.service");
let CircuitBreakerController = class CircuitBreakerController {
    circuitService;
    constructor(circuitService) {
        this.circuitService = circuitService;
    }
    async getCurrentCircuits() {
        return this.circuitService.getCurrentCircuitBreakers();
    }
    async getSymbolHistory(symbol, days) {
        return this.circuitService.getCircuitHistory(symbol, days ? parseInt(days) : 30);
    }
    async getFrequentCircuits(days) {
        return this.circuitService.getFrequentCircuitStocks(days ? parseInt(days) : 30);
    }
    async getCircuitStats() {
        return this.circuitService.getCircuitStatistics();
    }
};
exports.CircuitBreakerController = CircuitBreakerController;
__decorate([
    (0, common_1.Get)('current'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], CircuitBreakerController.prototype, "getCurrentCircuits", null);
__decorate([
    (0, common_1.Get)('history/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __param(1, (0, common_1.Query)('days')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, String]),
    __metadata("design:returntype", Promise)
], CircuitBreakerController.prototype, "getSymbolHistory", null);
__decorate([
    (0, common_1.Get)('frequent'),
    __param(0, (0, common_1.Query)('days')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], CircuitBreakerController.prototype, "getFrequentCircuits", null);
__decorate([
    (0, common_1.Get)('stats'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], CircuitBreakerController.prototype, "getCircuitStats", null);
exports.CircuitBreakerController = CircuitBreakerController = __decorate([
    (0, common_1.Controller)('market/circuit'),
    __metadata("design:paramtypes", [circuit_breaker_service_1.CircuitBreakerService])
], CircuitBreakerController);
//# sourceMappingURL=circuit-breaker.controller.js.map