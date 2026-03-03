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
exports.SentimentController = void 0;
const common_1 = require("@nestjs/common");
const sentiment_service_1 = require("./sentiment.service");
let SentimentController = class SentimentController {
    sentimentService;
    constructor(sentimentService) {
        this.sentimentService = sentimentService;
    }
    async getLatestNews(limit) {
        return this.sentimentService.getLatestNews(limit ? Number(limit) : 10);
    }
    async getSymbolSentiment(symbol) {
        return this.sentimentService.getSymbolSentiment(symbol);
    }
    async getMarketSentiment() {
        return this.sentimentService.getMarketOverview();
    }
};
exports.SentimentController = SentimentController;
__decorate([
    (0, common_1.Get)('latest'),
    __param(0, (0, common_1.Query)('limit')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], SentimentController.prototype, "getLatestNews", null);
__decorate([
    (0, common_1.Get)('symbol/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], SentimentController.prototype, "getSymbolSentiment", null);
__decorate([
    (0, common_1.Get)('overview'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], SentimentController.prototype, "getMarketSentiment", null);
exports.SentimentController = SentimentController = __decorate([
    (0, common_1.Controller)('market/sentiment'),
    __metadata("design:paramtypes", [sentiment_service_1.SentimentService])
], SentimentController);
//# sourceMappingURL=sentiment.controller.js.map