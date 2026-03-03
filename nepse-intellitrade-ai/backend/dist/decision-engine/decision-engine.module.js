"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.DecisionEngineModule = void 0;
const common_1 = require("@nestjs/common");
const axios_1 = require("@nestjs/axios");
const typeorm_1 = require("@nestjs/typeorm");
const decision_service_1 = require("./decision.service");
const decision_controller_1 = require("./decision.controller");
const rules_engine_service_1 = require("./rules-engine.service");
const scoring_service_1 = require("./scoring.service");
const signal_generator_service_1 = require("./signal-generator.service");
const trading_signal_entity_1 = require("./entities/trading-signal.entity");
const floorsheet_intelligence_entity_1 = require("./entities/floorsheet-intelligence.entity");
const market_module_1 = require("../market/market.module");
const ml_module_1 = require("../ml/ml.module");
const fundamental_module_1 = require("../fundamental/fundamental.module");
let DecisionEngineModule = class DecisionEngineModule {
};
exports.DecisionEngineModule = DecisionEngineModule;
exports.DecisionEngineModule = DecisionEngineModule = __decorate([
    (0, common_1.Module)({
        imports: [
            typeorm_1.TypeOrmModule.forFeature([trading_signal_entity_1.TradingSignal, floorsheet_intelligence_entity_1.FloorsheetIntelligence]),
            axios_1.HttpModule,
            market_module_1.MarketModule,
            ml_module_1.MlModule,
            fundamental_module_1.FundamentalModule,
        ],
        controllers: [decision_controller_1.DecisionController],
        providers: [
            decision_service_1.DecisionService,
            rules_engine_service_1.RulesEngineService,
            scoring_service_1.ScoringService,
            signal_generator_service_1.SignalGeneratorService,
        ],
        exports: [decision_service_1.DecisionService],
    })
], DecisionEngineModule);
//# sourceMappingURL=decision-engine.module.js.map