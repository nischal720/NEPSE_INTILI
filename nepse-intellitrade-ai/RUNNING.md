# NEPSE IntelliTrade AI - Quick Start

## 🚀 Running the Application

### Prerequisites

- Node.js 18+
- Python 3.9+
- MySQL 8.0+
- npm/yarn

### 1. Database Setup

```bash
mysql -u root -p
CREATE DATABASE nepse_intellitrade CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nepse_intellitrade;
SOURCE database/schema.sql;
```

### 2. Backend Setup

```bash
cd backend
npm install
cp .env.example .env
# Edit .env with your database credentials
npm run start:dev
```

Backend will run on: http://localhost:3000

### 3. ML Service Setup

```bash
cd ml-service
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database credentials
uvicorn main:app --reload --port 8001
```

ML Service will run on: http://localhost:8001

### 4. Frontend Setup

```bash
cd frontend
npm install
# Create .env.local if needed
npm run dev
```

Frontend will run on: http://localhost:3001

## 📊 Available Pages

- **Home**: http://localhost:3001 - Dashboard with market overview and recent signals
- **Market**: http://localhost:3001/market - Sector performance and top movers
- **Signals**: http://localhost:3001/signals - All AI signals with filtering
- **Predictor**: http://localhost:3001/predictor - Analyze individual stocks

## 🔑 Key Features

✅ No authentication required - all features accessible  
✅ Live market data and NEPSE index  
✅ AI-powered trading signals (BUY/SELL/WAIT)  
✅ Sector performance analysis  
✅ Top gainers/losers tracking  
✅ Comprehensive stock analysis with ML predictions  
✅ Risk management with auto-generated stop-loss and targets

## 📝 API Endpoints

### Market

- `GET /api/market/overview` - Market overview
- `GET /api/market/top-movers` - Top gainers/losers
- `GET /api/market/sectors` - Sector performance

### Signals

- `GET /api/signals/analyze/:symbol` - Analyze stock
- `GET /api/signals/recent` - Recent signals
- `GET /api/signals/all` - All signals (paginated)

## ⚠️ Important Notes

1. **Data Required**: The application needs data in the database. Run the ML service scrapers to populate market data.
2. **ML Models**: Ensure ML models are trained before generating predictions.
3. **No Authentication**: All endpoints are publicly accessible.

## 🛠️ Development

- Backend: NestJS (TypeScript)
- ML Service: FastAPI (Python)
- Frontend: Next.js 14 (React, TypeScript, Tailwind CSS)
- Database: MySQL

For detailed implementation walkthrough, see [walkthrough.md](file:///C:/Users/DGHub/.gemini/antigravity/brain/465c40b8-4294-4041-a6a7-a492ffa1d803/walkthrough.md)
