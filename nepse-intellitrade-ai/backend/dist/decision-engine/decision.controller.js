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
exports.DecisionController = void 0;
const common_1 = require("@nestjs/common");
const decision_service_1 = require("./decision.service");
let DecisionController = class DecisionController {
    decisionService;
    constructor(decisionService) {
        this.decisionService = decisionService;
    }
    async analyzeStock(symbol) {
        return this.decisionService.analyzeStock(symbol);
    }
    async getAllSignals(type, minConfidence, page = '1', limit = '20') {
        return this.decisionService.getAllSignals(type, minConfidence ? parseFloat(minConfidence) : undefined, parseInt(page), parseInt(limit));
    }
    async getRecentSignals(limit = '20') {
        return this.decisionService.getRecentSignals(parseInt(limit));
    }
    async getTopSignals(type = 'BUY', minConfidence = 70) {
        return this.decisionService.getTopSignals(type, minConfidence);
    }
    async getSignal(symbol) {
        return this.decisionService.getSignal(symbol);
    }
};
exports.DecisionController = DecisionController;
__decorate([
    (0, common_1.Get)('analyze/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], DecisionController.prototype, "analyzeStock", null);
__decorate([
    (0, common_1.Get)('all'),
    __param(0, (0, common_1.Query)('type')),
    __param(1, (0, common_1.Query)('minConfidence')),
    __param(2, (0, common_1.Query)('page')),
    __param(3, (0, common_1.Query)('limit')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, String, String, String]),
    __metadata("design:returntype", Promise)
], DecisionController.prototype, "getAllSignals", null);
__decorate([
    (0, common_1.Get)('recent'),
    __param(0, (0, common_1.Query)('limit')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], DecisionController.prototype, "getRecentSignals", null);
__decorate([
    (0, common_1.Get)('list/all'),
    __param(0, (0, common_1.Query)('type')),
    __param(1, (0, common_1.Query)('minConfidence')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, Number]),
    __metadata("design:returntype", Promise)
], DecisionController.prototype, "getTopSignals", null);
__decorate([
    (0, common_1.Get)(':symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], DecisionController.prototype, "getSignal", null);
exports.DecisionController = DecisionController = __decorate([
    (0, common_1.Controller)('signals'),
    __metadata("design:paramtypes", [decision_service_1.DecisionService])
], DecisionController);
//# sourceMappingURL=decision.controller.js.map