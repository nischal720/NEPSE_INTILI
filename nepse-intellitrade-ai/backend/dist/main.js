"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
const crypto = require("crypto");
if (!globalThis.crypto) {
    globalThis.crypto = crypto.webcrypto;
}
const core_1 = require("@nestjs/core");
const common_1 = require("@nestjs/common");
const config_1 = require("@nestjs/config");
const app_module_1 = require("./app.module");
async function bootstrap() {
    const app = await core_1.NestFactory.create(app_module_1.AppModule);
    const configService = app.get(config_1.ConfigService);
    app.enableCors({
        origin: [
            configService.get('CORS_ORIGIN'),
            'http://localhost:3000',
            'http://localhost:4000',
            'http://172.16.16.78:3000',
            'http://172.16.16.78:4000',
        ].filter(Boolean),
        credentials: true,
    });
    app.useGlobalPipes(new common_1.ValidationPipe({
        whitelist: true,
        transform: true,
    }));
    app.setGlobalPrefix('api');
    const port = configService.get('PORT') || 3000;
    await app.listen(port);
    console.log(`🚀 NEPSE IntelliTrade AI Backend running on: http://localhost:${port}`);
    console.log(`📊 API: http://localhost:${port}/api`);
}
bootstrap();
//# sourceMappingURL=main.js.map