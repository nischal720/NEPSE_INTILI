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
exports.TechnicalIndicator = void 0;
const typeorm_1 = require("typeorm");
let TechnicalIndicator = class TechnicalIndicator {
    id;
    symbol;
    date;
    ema20;
    ema50;
    ema200;
    emaSlope;
    rsi14;
    macd;
    macdSignal;
    macdHistogram;
    atr;
    volumeRatio;
    createdAt;
};
exports.TechnicalIndicator = TechnicalIndicator;
__decorate([
    (0, typeorm_1.PrimaryGeneratedColumn)('increment', { type: 'bigint' }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "id", void 0);
__decorate([
    (0, typeorm_1.Column)({ length: 20 }),
    __metadata("design:type", String)
], TechnicalIndicator.prototype, "symbol", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'date' }),
    __metadata("design:type", Date)
], TechnicalIndicator.prototype, "date", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'ema_20', type: 'decimal', precision: 10, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "ema20", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'ema_50', type: 'decimal', precision: 10, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "ema50", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'ema_200', type: 'decimal', precision: 10, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "ema200", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'ema_slope', type: 'decimal', precision: 6, scale: 4, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "emaSlope", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'rsi_14', type: 'decimal', precision: 6, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "rsi14", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'decimal', precision: 10, scale: 4, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "macd", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'macd_signal', type: 'decimal', precision: 10, scale: 4, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "macdSignal", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'macd_histogram', type: 'decimal', precision: 10, scale: 4, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "macdHistogram", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'decimal', precision: 10, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "atr", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'volume_ratio', type: 'decimal', precision: 6, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], TechnicalIndicator.prototype, "volumeRatio", void 0);
__decorate([
    (0, typeorm_1.CreateDateColumn)({ name: 'created_at' }),
    __metadata("design:type", Date)
], TechnicalIndicator.prototype, "createdAt", void 0);
exports.TechnicalIndicator = TechnicalIndicator = __decorate([
    (0, typeorm_1.Entity)('technical_indicators'),
    (0, typeorm_1.Unique)(['symbol', 'date']),
    (0, typeorm_1.Index)(['symbol', 'date'])
], TechnicalIndicator);
//# sourceMappingURL=technical-indicator.entity.js.map