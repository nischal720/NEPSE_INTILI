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
var PortfolioService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.PortfolioService = void 0;
const common_1 = require("@nestjs/common");
const axios_1 = require("@nestjs/axios");
const rxjs_1 = require("rxjs");
let PortfolioService = PortfolioService_1 = class PortfolioService {
    httpService;
    logger = new common_1.Logger(PortfolioService_1.name);
    mlServiceUrl = process.env.ML_SERVICE_URL || 'http://localhost:8001';
    constructor(httpService) {
        this.httpService = httpService;
    }
    async optimizePortfolio(symbols, strategy, constraints) {
        try {
            const response = await (0, rxjs_1.firstValueFrom)(this.httpService.post(`${this.mlServiceUrl}/portfolio/optimize`, {
                symbols,
                strategy,
                constraints
            }));
            return {
                success: true,
                data: response.data
            };
        }
        catch (error) {
            this.logger.error(`Portfolio optimization error: ${error.message}`);
            const equalWeight = 100 / symbols.length;
            const allocation = {};
            symbols.forEach(symbol => {
                allocation[symbol] = parseFloat(equalWeight.toFixed(2));
            });
            return {
                success: true,
                data: {
                    strategy: 'EQUAL_WEIGHT',
                    allocation,
                    expected_return: 0,
                    expected_volatility: 0,
                    sharpe_ratio: 0,
                    note: 'ML service unavailable, using equal weight allocation'
                }
            };
        }
    }
    async getPreBuiltPortfolios(sector) {
        const portfolios = [
            {
                name: 'Banking Sector - Growth',
                sector: 'Commercial Banks',
                symbols: ['NICA', 'NIFRA', 'PRVU', 'KBL'],
                strategy: 'sharpe',
                description: 'High growth potential banking stocks'
            },
            {
                name: 'Hydropower - Stable Income',
                sector: 'Hydro Power',
                symbols: ['HIDCL', 'CHCL', 'NHPC'],
                strategy: 'min_variance',
                description: 'Low volatility hydropower portfolio'
            },
            {
                name: 'Diversified - Balanced',
                sector: 'Multi-Sector',
                symbols: ['NICA', 'HIDCL', 'NLIC', 'NTC'],
                strategy: 'risk_parity',
                description: 'Balanced portfolio across sectors'
            }
        ];
        if (sector) {
            return portfolios.filter(p => p.sector === sector);
        }
        return portfolios;
    }
    async getSectorAllocation(sector) {
        return {
            sector,
            total_market_cap: 0,
            top_stocks: [
                { symbol: 'NICA', weight: 30, market_cap: 0 },
                { symbol: 'NIFRA', weight: 25, market_cap: 0 },
                { symbol: 'PRVU', weight: 20, market_cap: 0 },
            ]
        };
    }
};
exports.PortfolioService = PortfolioService;
exports.PortfolioService = PortfolioService = PortfolioService_1 = __decorate([
    (0, common_1.Injectable)(),
    __metadata("design:paramtypes", [axios_1.HttpService])
], PortfolioService);
//# sourceMappingURL=portfolio.service.js.map