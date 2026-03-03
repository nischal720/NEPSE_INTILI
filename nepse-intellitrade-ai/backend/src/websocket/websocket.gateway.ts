import {
  WebSocketGateway,
  WebSocketServer,
  SubscribeMessage,
  OnGatewayConnection,
  OnGatewayDisconnect,
} from '@nestjs/websockets';
import { Server, Socket } from 'socket.io';
import { Logger } from '@nestjs/common';

@WebSocketGateway({ cors: true })
export class WebsocketGateway implements OnGatewayConnection, OnGatewayDisconnect {
  @WebSocketServer()
  server: Server;

  private logger = new Logger('WebsocketGateway');
  private subscriptions: Map<string, Set<string>> = new Map(); // clientId -> symbols

  handleConnection(client: Socket) {
    this.logger.log(`Client connected: ${client.id}`);
  }

  handleDisconnect(client: Socket) {
    this.logger.log(`Client disconnected: ${client.id}`);
    this.subscriptions.delete(client.id);
  }

  @SubscribeMessage('subscribe')
  handleSubscribe(client: Socket, symbols: string[]) {
    this.subscriptions.set(client.id, new Set(symbols));
    this.logger.log(`Client ${client.id} subscribed to: ${symbols.join(', ')}`);
    return { event: 'subscribed', data: symbols };
  }

  @SubscribeMessage('unsubscribe')
  handleUnsubscribe(client: Socket, symbols: string[]) {
    const clientSubscriptions = this.subscriptions.get(client.id);
    if (clientSubscriptions) {
      symbols.forEach(symbol => clientSubscriptions.delete(symbol));
    }
    return { event: 'unsubscribed', data: symbols };
  }

  // Broadcast market update
  broadcastMarketUpdate(data: any) {
    this.server.emit('market_update', data);
  }

  // Broadcast signal update
  broadcastSignalUpdate(data: any) {
    this.server.emit('signal_update', data);
  }

  // Broadcast alert
  broadcastAlert(data: any) {
    this.server.emit('alert_triggered', data);
  }
}
