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
var MlClientService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.MlClientService = void 0;
const common_1 = require("@nestjs/common");
const axios_1 = require("@nestjs/axios");
const config_1 = require("@nestjs/config");
const rxjs_1 = require("rxjs");
let MlClientService = MlClientService_1 = class MlClientService {
    httpService;
    configService;
    logger = new common_1.Logger(MlClientService_1.name);
    mlServiceUrl;
    constructor(httpService, configService) {
        this.httpService = httpService;
        this.configService = configService;
        this.mlServiceUrl = this.configService.get('ML_SERVICE_URL') || 'http://localhost:8001';
    }
    async predictTrend(symbol) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post(`${this.mlServiceUrl}/api/ml/predict/trend`, { symbol }));
            return response.data;
        }
        catch (error) {
            const details = error.response?.data?.detail || error.message;
            this.logger.error(`Trend prediction failed for ${symbol}: ${details}`);
            return null;
        }
    }
    async predictPriceRange(symbol) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post(`${this.mlServiceUrl}/api/ml/predict/price-range`, { symbol }));
            return response.data;
        }
        catch (error) {
            const details = error.response?.data?.detail || error.message;
            this.logger.error(`Price range prediction failed for ${symbol}: ${details}`);
            return null;
        }
    }
    async predictSmartMoney(symbol) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post(`${this.mlServiceUrl}/api/ml/predict/smart-money`, { symbol }));
            return response.data;
        }
        catch (error) {
            const details = error.response?.data?.detail || error.message;
            this.logger.error(`Smart money prediction failed for ${symbol}: ${details}`);
            return null;
        }
    }
    async getModelStatus() {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.get(`${this.mlServiceUrl}/api/ml/models/status`));
            return response.data;
        }
        catch (error) {
            this.logger.error(`ML service status check failed: ${error.message}`);
            return null;
        }
    }
    async triggerRefresh() {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post(`${this.mlServiceUrl}/api/ml/refresh`, {}));
            return response.data;
        }
        catch (error) {
            this.logger.error(`ML system refresh trigger failed: ${error.message}`);
            return { status: 'error', message: error.message };
        }
    }
    async triggerIndexRefresh() {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post(`${this.mlServiceUrl}/api/ml/refresh/index`, {}));
            return response.data;
        }
        catch (error) {
            this.logger.error(`ML index refresh trigger failed: ${error.message}`);
            return { status: 'error', message: error.message };
        }
    }
};
exports.MlClientService = MlClientService;
exports.MlClientService = MlClientService = MlClientService_1 = __decorate([
    (0, common_1.Injectable)(),
    __metadata("design:paramtypes", [axios_1.HttpService,
        config_1.ConfigService])
], MlClientService);
//# sourceMappingURL=ml-client.service.js.map