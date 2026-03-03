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
exports.PredictionsController = void 0;
const common_1 = require("@nestjs/common");
const predictions_service_1 = require("./predictions.service");
let PredictionsController = class PredictionsController {
    predictionsService;
    constructor(predictionsService) {
        this.predictionsService = predictionsService;
    }
    async getPredictions(symbol, horizon) {
        return this.predictionsService.getPricePredictions(symbol, horizon);
    }
    async getSupportResistance(symbol) {
        return this.predictionsService.getSupportResistanceLevels(symbol);
    }
    async getSectorRotation() {
        return this.predictionsService.getSectorRotation();
    }
    async getMarketSentiment() {
        return this.predictionsService.getMarketSentiment();
    }
    async getTwoStagePrediction(symbol) {
        return this.predictionsService.getTwoStagePrediction(symbol);
    }
    async getTradableSignals(limit, direction) {
        return this.predictionsService.getTradableSignals(limit, direction);
    }
    async getHighConfidenceSignals(minConfidence) {
        return this.predictionsService.getHighConfidenceSignals(minConfidence);
    }
};
exports.PredictionsController = PredictionsController;
__decorate([
    (0, common_1.Get)('predictions/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __param(1, (0, common_1.Query)('horizon')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String, String]),
    __metadata("design:returntype", Promise)
], PredictionsController.prototype, "getPredictions", null);
__decorate([
    (0, common_1.Get)('support-resistance/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], PredictionsController.prototype, "getSupportResistance", null);
__decorate([
    (0, common_1.Get)('sector-rotation'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], PredictionsController.prototype, "getSectorRotation", null);
__decorate([
    (0, common_1.Get)('market-sentiment'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], PredictionsController.prototype, "getMarketSentiment", null);
__decorate([
    (0, common_1.Get)('two-stage/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], PredictionsController.prototype, "getTwoStagePrediction", null);
__decorate([
    (0, common_1.Get)('tradable-signals'),
    __param(0, (0, common_1.Query)('limit')),
    __param(1, (0, common_1.Query)('direction')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [Number, String]),
    __metadata("design:returntype", Promise)
], PredictionsController.prototype, "getTradableSignals", null);
__decorate([
    (0, common_1.Get)('high-confidence-signals'),
    __param(0, (0, common_1.Query)('min_confidence')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [Number]),
    __metadata("design:returntype", Promise)
], PredictionsController.prototype, "getHighConfidenceSignals", null);
exports.PredictionsController = PredictionsController = __decorate([
    (0, common_1.Controller)('ml'),
    __metadata("design:paramtypes", [predictions_service_1.PredictionsService])
], PredictionsController);
//# sourceMappingURL=predictions.controller.js.map