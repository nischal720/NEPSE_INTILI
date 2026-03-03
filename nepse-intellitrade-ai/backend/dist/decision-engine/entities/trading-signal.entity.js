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
Object.defineProperty(exports, "__esModule", { value: true });
exports.TradingSignal = void 0;
const typeorm_1 = require("typeorm");
let TradingSignal = class TradingSignal {
    id;
    symbol;
    signalDate;
    signalType;
    confidence;
    riskLevel;
    timeHorizon;
    entryPrice;
    stopLoss;
    target1;
    target2;
    reasoning;
    scoreBreakdown;
    createdAt;
};
exports.TradingSignal = TradingSignal;
__decorate([
    (0, typeorm_1.PrimaryGeneratedColumn)(),
    __metadata("design:type", Number)
], TradingSignal.prototype, "id", void 0);
__decorate([
    (0, typeorm_1.Column)({ length: 20 }),
    __metadata("design:type", String)
], TradingSignal.prototype, "symbol", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'signal_date', type: 'date' }),
    __metadata("design:type", Date)
], TradingSignal.prototype, "signalDate", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'signal_type', length: 20 }),
    __metadata("design:type", String)
], TradingSignal.prototype, "signalType", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'decimal', precision: 5, scale: 2 }),
    __metadata("design:type", Number)
], TradingSignal.prototype, "confidence", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'risk_level', length: 20 }),
    __metadata("design:type", String)
], TradingSignal.prototype, "riskLevel", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'time_horizon', length: 20 }),
    __metadata("design:type", String)
], TradingSignal.prototype, "timeHorizon", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'entry_price', type: 'decimal', precision: 10, scale: 2 }),
    __metadata("design:type", Number)
], TradingSignal.prototype, "entryPrice", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'stop_loss', type: 'decimal', precision: 10, scale: 2 }),
    __metadata("design:type", Number)
], TradingSignal.prototype, "stopLoss", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'target_1', type: 'decimal', precision: 10, scale: 2 }),
    __metadata("design:type", Number)
], TradingSignal.prototype, "target1", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'target_2', type: 'decimal', precision: 10, scale: 2 }),
    __metadata("design:type", Number)
], TradingSignal.prototype, "target2", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'text' }),
    __metadata("design:type", String)
], TradingSignal.prototype, "reasoning", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'score_breakdown', type: 'json', nullable: true }),
    __metadata("design:type", Object)
], TradingSignal.prototype, "scoreBreakdown", void 0);
__decorate([
    (0, typeorm_1.CreateDateColumn)({ name: 'created_at' }),
    __metadata("design:type", Date)
], TradingSignal.prototype, "createdAt", void 0);
exports.TradingSignal = TradingSignal = __decorate([
    (0, typeorm_1.Entity)('trading_signals'),
    (0, typeorm_1.Index)(['symbol', 'signalDate'])
], TradingSignal);
//# sourceMappingURL=trading-signal.entity.js.map