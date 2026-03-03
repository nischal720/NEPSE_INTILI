import { Injectable, Logger } from '@nestjs/common';
import { HttpService } from '@nestjs/axios';
import { ConfigService } from '@nestjs/config';
import { firstValueFrom } from 'rxjs';

@Injectable()
export class MlClientService {
  private readonly logger = new Logger(MlClientService.name);
  private readonly mlServiceUrl: string;

  constructor(
    private readonly httpService: HttpService,
    private readonly configService: ConfigService,
  ) {
    this.mlServiceUrl = this.configService.get('ML_SERVICE_URL') || 'http://localhost:8001';
  }

  async predictTrend(symbol: string) {
    try {
      const response = await firstValueFrom(
        this.httpService.post(`${this.mlServiceUrl}/api/ml/predict/trend`, { symbol }),
      ) as any;
      return response.data;
    } catch (error) {
      const details = error.response?.data?.detail || error.message;
      this.logger.error(`Trend prediction failed for ${symbol}: ${details}`);
      return null;
    }
  }

  async predictPriceRange(symbol: string) {
    try {
      const response = await firstValueFrom(
        this.httpService.post(`${this.mlServiceUrl}/api/ml/predict/price-range`, { symbol }),
      ) as any;
      return response.data;
    } catch (error) {
      const details = error.response?.data?.detail || error.message;
      this.logger.error(`Price range prediction failed for ${symbol}: ${details}`);
      return null;
    }
  }

  async predictSmartMoney(symbol: string) {
    try {
      const response = await firstValueFrom(
        this.httpService.post(`${this.mlServiceUrl}/api/ml/predict/smart-money`, { symbol }),
      ) as any;
      return response.data;
    } catch (error) {
      const details = error.response?.data?.detail || error.message;
      this.logger.error(`Smart money prediction failed for ${symbol}: ${details}`);
      return null;
    }
  }

  async getModelStatus() {
    try {
      const response = await firstValueFrom(
        this.httpService.get(`${this.mlServiceUrl}/api/ml/models/status`),
      ) as any;
      return response.data;
    } catch (error) {
      this.logger.error(`ML service status check failed: ${error.message}`);
      return null;
    }
  }

  async triggerRefresh() {
    try {
      const response = await firstValueFrom(
        this.httpService.post(`${this.mlServiceUrl}/api/ml/refresh`, {}),
      ) as any;
      return response.data;
    } catch (error) {
      this.logger.error(`ML system refresh trigger failed: ${error.message}`);
      return { status: 'error', message: error.message };
    }
  }

  async triggerIndexRefresh() {
    try {
      const response = await firstValueFrom(
        this.httpService.post(`${this.mlServiceUrl}/api/ml/refresh/index`, {}),
      ) as any;
      return response.data;
    } catch (error) {
      this.logger.error(`ML index refresh trigger failed: ${error.message}`);
      return { status: 'error', message: error.message };
    }
  }
}
