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
exports.CorporateController = void 0;
const common_1 = require("@nestjs/common");
const corporate_service_1 = require("./corporate.service");
let CorporateController = class CorporateController {
    corporateService;
    constructor(corporateService) {
        this.corporateService = corporateService;
    }
    async getActions(type) {
        return this.corporateService.getActions(type);
    }
    async getUpcomingBookClosure() {
        return this.corporateService.getUpcomingBookClosures();
    }
    async getSymbolActions(symbol) {
        return this.corporateService.getActionsBySymbol(symbol);
    }
};
exports.CorporateController = CorporateController;
__decorate([
    (0, common_1.Get)('actions'),
    __param(0, (0, common_1.Query)('type')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], CorporateController.prototype, "getActions", null);
__decorate([
    (0, common_1.Get)('book-closure'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", []),
    __metadata("design:returntype", Promise)
], CorporateController.prototype, "getUpcomingBookClosure", null);
__decorate([
    (0, common_1.Get)('symbol/:symbol'),
    __param(0, (0, common_1.Param)('symbol')),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [String]),
    __metadata("design:returntype", Promise)
], CorporateController.prototype, "getSymbolActions", null);
exports.CorporateController = CorporateController = __decorate([
    (0, common_1.Controller)('market/corporate'),
    __metadata("design:paramtypes", [corporate_service_1.CorporateService])
], CorporateController);
//# sourceMappingURL=corporate.controller.js.map