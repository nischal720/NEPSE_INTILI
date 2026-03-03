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
exports.WebsocketGateway = void 0;
const websockets_1 = require("@nestjs/websockets");
const socket_io_1 = require("socket.io");
const common_1 = require("@nestjs/common");
let WebsocketGateway = class WebsocketGateway {
    server;
    logger = new common_1.Logger('WebsocketGateway');
    subscriptions = new Map();
    handleConnection(client) {
        this.logger.log(`Client connected: ${client.id}`);
    }
    handleDisconnect(client) {
        this.logger.log(`Client disconnected: ${client.id}`);
        this.subscriptions.delete(client.id);
    }
    handleSubscribe(client, symbols) {
        this.subscriptions.set(client.id, new Set(symbols));
        this.logger.log(`Client ${client.id} subscribed to: ${symbols.join(', ')}`);
        return { event: 'subscribed', data: symbols };
    }
    handleUnsubscribe(client, symbols) {
        const clientSubscriptions = this.subscriptions.get(client.id);
        if (clientSubscriptions) {
            symbols.forEach(symbol => clientSubscriptions.delete(symbol));
        }
        return { event: 'unsubscribed', data: symbols };
    }
    broadcastMarketUpdate(data) {
        this.server.emit('market_update', data);
    }
    broadcastSignalUpdate(data) {
        this.server.emit('signal_update', data);
    }
    broadcastAlert(data) {
        this.server.emit('alert_triggered', data);
    }
};
exports.WebsocketGateway = WebsocketGateway;
__decorate([
    (0, websockets_1.WebSocketServer)(),
    __metadata("design:type", socket_io_1.Server)
], WebsocketGateway.prototype, "server", void 0);
__decorate([
    (0, websockets_1.SubscribeMessage)('subscribe'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [socket_io_1.Socket, Array]),
    __metadata("design:returntype", void 0)
], WebsocketGateway.prototype, "handleSubscribe", null);
__decorate([
    (0, websockets_1.SubscribeMessage)('unsubscribe'),
    __metadata("design:type", Function),
    __metadata("design:paramtypes", [socket_io_1.Socket, Array]),
    __metadata("design:returntype", void 0)
], WebsocketGateway.prototype, "handleUnsubscribe", null);
exports.WebsocketGateway = WebsocketGateway = __decorate([
    (0, websockets_1.WebSocketGateway)({ cors: true })
], WebsocketGateway);
//# sourceMappingURL=websocket.gateway.js.map