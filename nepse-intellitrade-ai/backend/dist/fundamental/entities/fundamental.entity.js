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
exports.Fundamental = void 0;
const typeorm_1 = require("typeorm");
let Fundamental = class Fundamental {
    id;
    symbol;
    fiscalYear;
    eps;
    roe;
    roa;
    pbRatio;
    peRatio;
    netWorth;
    paidUpCapital;
    dividendPercent;
    bookValue;
    updatedAt;
};
exports.Fundamental = Fundamental;
__decorate([
    (0, typeorm_1.PrimaryGeneratedColumn)('increment', { type: 'bigint' }),
    __metadata("design:type", Number)
], Fundamental.prototype, "id", void 0);
__decorate([
    (0, typeorm_1.Column)({ length: 20 }),
    __metadata("design:type", String)
], Fundamental.prototype, "symbol", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'fiscal_year', length: 10 }),
    __metadata("design:type", String)
], Fundamental.prototype, "fiscalYear", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'decimal', precision: 10, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "eps", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'decimal', precision: 6, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "roe", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'decimal', precision: 6, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "roa", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'pb_ratio', type: 'decimal', precision: 6, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "pbRatio", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'pe_ratio', type: 'decimal', precision: 6, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "peRatio", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'net_worth', type: 'decimal', precision: 15, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "netWorth", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'paid_up_capital', type: 'decimal', precision: 15, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "paidUpCapital", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'dividend_percent', type: 'decimal', precision: 6, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "dividendPercent", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'book_value', type: 'decimal', precision: 10, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], Fundamental.prototype, "bookValue", void 0);
__decorate([
    (0, typeorm_1.UpdateDateColumn)({ name: 'updated_at' }),
    __metadata("design:type", Date)
], Fundamental.prototype, "updatedAt", void 0);
exports.Fundamental = Fundamental = __decorate([
    (0, typeorm_1.Entity)('fundamentals'),
    (0, typeorm_1.Unique)(['symbol', 'fiscalYear']),
    (0, typeorm_1.Index)(['symbol'])
], Fundamental);
//# sourceMappingURL=fundamental.entity.js.map