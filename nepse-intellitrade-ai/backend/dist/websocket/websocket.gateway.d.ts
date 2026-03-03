import { OnGatewayConnection, OnGatewayDisconnect } from '@nestjs/websockets';
import { Server, Socket } from 'socket.io';
export declare class WebsocketGateway implements OnGatewayConnection, OnGatewayDisconnect {
    server: Server;
    private logger;
    private subscriptions;
    handleConnection(client: Socket): void;
    handleDisconnect(client: Socket): void;
    handleSubscribe(client: Socket, symbols: string[]): {
        event: string;
        data: string[];
    };
    handleUnsubscribe(client: Socket, symbols: string[]): {
        event: string;
        data: string[];
    };
    broadcastMarketUpdate(data: any): void;
    broadcastSignalUpdate(data: any): void;
    broadcastAlert(data: any): void;
}
