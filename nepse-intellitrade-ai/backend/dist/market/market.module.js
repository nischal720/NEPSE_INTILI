"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.MarketModule = void 0;
const common_1 = require("@nestjs/common");
const typeorm_1 = require("@nestjs/typeorm");
const market_service_1 = require("./market.service");
const market_controller_1 = require("./market.controller");
const circuit_breaker_controller_1 = require("./circuit-breaker.controller");
const circuit_breaker_service_1 = require("./circuit-breaker.service");
const ipo_controller_1 = require("./ipo.controller");
const ipo_service_1 = require("./ipo.service");
const broker_controller_1 = require("./broker.controller");
const broker_service_1 = require("./broker.service");
const watchlist_controller_1 = require("./watchlist.controller");
const watchlist_service_1 = require("./watchlist.service");
const corporate_controller_1 = require("./corporate.controller");
const corporate_service_1 = require("./corporate.service");
const sentiment_controller_1 = require("./sentiment.controller");
const sentiment_service_1 = require("./sentiment.service");
const market_data_entity_1 = require("./entities/market-data.entity");
const technical_indicator_entity_1 = require("./entities/technical-indicator.entity");
const company_info_entity_1 = require("./entities/company-info.entity");
const ml_module_1 = require("../ml/ml.module");
let MarketModule = class MarketModule {
};
exports.MarketModule = MarketModule;
exports.MarketModule = MarketModule = __decorate([
    (0, common_1.Module)({
        imports: [
            typeorm_1.TypeOrmModule.forFeature([market_data_entity_1.MarketData, technical_indicator_entity_1.TechnicalIndicator, company_info_entity_1.CompanyInfo]),
            ml_module_1.MlModule
        ],
        controllers: [
            market_controller_1.MarketController,
            circuit_breaker_controller_1.CircuitBreakerController,
            ipo_controller_1.IpoController,
            broker_controller_1.BrokerController,
            watchlist_controller_1.WatchlistController,
            corporate_controller_1.CorporateController,
            sentiment_controller_1.SentimentController
        ],
        providers: [
            market_service_1.MarketService,
            circuit_breaker_service_1.CircuitBreakerService,
            ipo_service_1.IpoService,
            broker_service_1.BrokerService,
            watchlist_service_1.WatchlistService,
            corporate_service_1.CorporateService,
            sentiment_service_1.SentimentService
        ],
        exports: [
            market_service_1.MarketService,
            circuit_breaker_service_1.CircuitBreakerService,
            ipo_service_1.IpoService,
            broker_service_1.BrokerService,
            watchlist_service_1.WatchlistService,
            corporate_service_1.CorporateService,
            sentiment_service_1.SentimentService
        ],
    })
], MarketModule);
//# sourceMappingURL=market.module.js.map