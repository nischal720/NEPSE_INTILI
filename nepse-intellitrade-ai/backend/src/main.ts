// Polyfill for crypto if not available globally (required by some versions of TypeORM/NestJS)
import * as crypto from 'crypto';
if (!globalThis.crypto) {
  (globalThis as any).crypto = (crypto as any).webcrypto;
}

import { NestFactory } from '@nestjs/core';
import { ValidationPipe } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  
  // Get config service
  const configService = app.get(ConfigService);
  
  // Enable CORS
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
  
  // Global validation pipe
  app.useGlobalPipes(
    new ValidationPipe({
      whitelist: true,
      transform: true,
    }),
  );
  
  // API prefix
  app.setGlobalPrefix('api');
  
  const port = configService.get('PORT') || 3000;
  await app.listen(port);
  
  console.log(`🚀 NEPSE IntelliTrade AI Backend running on: http://localhost:${port}`);
  console.log(`📊 API: http://localhost:${port}/api`);
}

bootstrap();
