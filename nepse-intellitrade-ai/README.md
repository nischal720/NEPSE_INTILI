# NEPSE IntelliTrade AI

AI-powered trading decision support platform for Nepal Stock Exchange (NEPSE).

## 🎯 Features

- **AI-Powered Signals**: BUY/WAIT/SELL recommendations with confidence scores
- **Floorsheet Intelligence**: Smart money accumulation/distribution detection
- **Risk Management**: Auto-generated stop-loss and targets
- **Real-time Updates**: WebSocket-based live market data
- **Explainable AI**: Clear reasoning for every signal

## 🏗️ Architecture

- **Backend**: NestJS (TypeScript)
- **ML Service**: FastAPI (Python)
- **Frontend**: Next.js (React)
- **Database**: MySQL
- **Cache**: Redis

## 📁 Project Structure

```
nepse-intellitrade-ai/
├── backend/          # NestJS API Gateway
├── ml-service/       # Python ML models
├── frontend/         # Next.js web app
└── database/         # SQL schema
```

## 🚀 Getting Started

### Quick Start with Docker (Recommended)

```bash
docker-compose up -d
```

See **[DOCKER_QUICKSTART.md](DOCKER_QUICKSTART.md)** for complete Docker setup and testing guide.

### Manual Setup

### Prerequisites

- Node.js 18+
- Python 3.9+
- MySQL 8.0+
- Redis 7+

### Backend Setup

```bash
cd backend
npm install
cp .env.example .env
# Edit .env with your database credentials
npm run start:dev
```

### ML Service Setup

```bash
cd ml-service
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database credentials
uvicorn main:app --reload
```

### Database Setup

```bash
mysql -u root -p
CREATE DATABASE nepse_intellitrade CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nepse_intellitrade;
SOURCE ../database/schema.sql;
```

## 📊 API Endpoints

- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/market/live` - Live market data
- `GET /api/signals/analyze/:symbol` - Analyze stock and get signal
- `GET /api/signals/:symbol` - Get latest signal for symbol

## ⚠️ Disclaimer

This system provides analytical insights based on historical data and statistical models. It does NOT constitute investment advice. Users are solely responsible for their trading decisions.

## 📝 License

MIT
