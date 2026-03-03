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
exports.FloorsheetIntelligence = void 0;
const typeorm_1 = require("typeorm");
let FloorsheetIntelligence = class FloorsheetIntelligence {
    id;
    symbol;
    date;
    accumulationScore;
    brokerConcentration;
    smartMoneySignal;
    topBuyerBroker;
    topSellerBroker;
    topBuyerQuantity;
    topSellerQuantity;
    createdAt;
};
exports.FloorsheetIntelligence = FloorsheetIntelligence;
__decorate([
    (0, typeorm_1.PrimaryGeneratedColumn)('increment', { type: 'bigint' }),
    __metadata("design:type", Number)
], FloorsheetIntelligence.prototype, "id", void 0);
__decorate([
    (0, typeorm_1.Column)({ length: 20 }),
    __metadata("design:type", String)
], FloorsheetIntelligence.prototype, "symbol", void 0);
__decorate([
    (0, typeorm_1.Column)({ type: 'date' }),
    __metadata("design:type", Date)
], FloorsheetIntelligence.prototype, "date", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'accumulation_score', type: 'decimal', precision: 5, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], FloorsheetIntelligence.prototype, "accumulationScore", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'broker_concentration', type: 'decimal', precision: 5, scale: 2, nullable: true }),
    __metadata("design:type", Number)
], FloorsheetIntelligence.prototype, "brokerConcentration", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'smart_money_signal', length: 20, nullable: true }),
    __metadata("design:type", String)
], FloorsheetIntelligence.prototype, "smartMoneySignal", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'top_buyer_broker', length: 10, nullable: true }),
    __metadata("design:type", String)
], FloorsheetIntelligence.prototype, "topBuyerBroker", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'top_seller_broker', length: 10, nullable: true }),
    __metadata("design:type", String)
], FloorsheetIntelligence.prototype, "topSellerBroker", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'top_buyer_quantity', type: 'bigint', nullable: true }),
    __metadata("design:type", Number)
], FloorsheetIntelligence.prototype, "topBuyerQuantity", void 0);
__decorate([
    (0, typeorm_1.Column)({ name: 'top_seller_quantity', type: 'bigint', nullable: true }),
    __metadata("design:type", Number)
], FloorsheetIntelligence.prototype, "topSellerQuantity", void 0);
__decorate([
    (0, typeorm_1.CreateDateColumn)({ name: 'created_at' }),
    __metadata("design:type", Date)
], FloorsheetIntelligence.prototype, "createdAt", void 0);
exports.FloorsheetIntelligence = FloorsheetIntelligence = __decorate([
    (0, typeorm_1.Entity)('floorsheet_intelligence'),
    (0, typeorm_1.Unique)(['symbol', 'date']),
    (0, typeorm_1.Index)(['symbol', 'date'])
], FloorsheetIntelligence);
//# sourceMappingURL=floorsheet-intelligence.entity.js.map