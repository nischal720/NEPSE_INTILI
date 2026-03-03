# 🚀 NEPSE IntelliTrade AI - Quick Start Guide

## What's Been Built

A complete AI-powered trading decision support platform for NEPSE with:

### ✅ ML Service (Python/FastAPI)

- **3 AI Models**: Trend classifier (XGBoost), Price projector (Monte Carlo), Smart money detector (Clustering)
- **Feature Engineering**: Technical indicators (EMA, RSI, MACD, ATR), Market context, Floorsheet intelligence
- **API**: FastAPI with 4 prediction endpoints

### ✅ Backend (NestJS)

- **Auth**: JWT authentication with registration/login
- **Market**: OHLCV data endpoints
- **Decision Engine**: Rules-first trading logic + weighted scoring + signal generation
- **WebSocket**: Real-time market updates gateway
- **ML Client**: Integration with Python ML service

### ✅ Database

- PostgreSQL schema with 13 tables
- Indexed for performance
- Complete data model for market, floorsheet, fundamentals, signals

### ✅ Frontend (Next.js)

- App Router setup
- TailwindCSS with custom trading theme
- Homepage dashboard
- Ready for feature development

---

## 🏃 Quick Start

### 1. Database

```bash
psql -U postgres
CREATE DATABASE nepse_intellitrade;
\c nepse_intellitrade
\i d:/NEW_PRO/nepse-intellitrade-ai/database/schema.sql
\q
```

### 2. ML Service

```bash
cd d:/NEW_PRO/nepse-intellitrade-ai/ml-service
pip install -r requirements.txt
cp .env.example .env
# Edit .env with database credentials
uvicorn main:app --reload --port 8001
```

Visit: http://localhost:8001/docs (FastAPI Swagger UI)

### 3. Backend

```bash
cd d:/NEW_PRO/nepse-intellitrade-ai/backend
# Dependencies already installed
cp .env.example .env
# Edit .env with:
# - Database credentials
# - JWT_SECRET (change this!)
# - ML_SERVICE_URL=http://localhost:8001
npm run start:dev
```

Visit: http://localhost:3000/api

### 4. Frontend

```bash
cd d:/NEW_PRO/nepse-intellitrade-ai/frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Visit: http://localhost:3000

---

## 📊 Test the System

### 1. Register User

```bash
curl -X POST http://localhost:3000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"trader@example.com","password":"password123"}'
```

### 2. Get Stock Analysis

```bash
curl http://localhost:3000/api/signals/analyze/NABIL
```

This will:

- Call ML service for trend prediction
- Call ML service for price range
- Call ML service for smart money analysis
- Apply trading rules
- Calculate weighted score
- Generate BUY/WAIT/SELL signal
- Create stop-loss and targets

---

## 🎯 Core Features

### Trading Signals

- **BUY**: 75-100% confidence
- **BUY_SPECULATIVE**: 60-74% confidence
- **WAIT**: 40-59% confidence
- **AVOID**: 0-39% confidence

### Signal Components

1. **Trend Strength** (25%): ML-predicted trend
2. **Volume** (15%): Volume confirmation
3. **Floorsheet** (30%): Smart money accumulation
4. **Market Context** (20%): Index + sector strength
5. **Fundamentals** (10%): Risk penalties

### Auto Trade Plan

Every BUY signal includes:

- Entry price (current LTP)
- Stop-loss (Entry - 1.5×ATR)
- Target 1 (Entry + 2×ATR) [2:1 R:R]
- Target 2 (Entry + 3×ATR) [3:1 R:R]

---

## 📁 Project Structure

```
nepse-intellitrade-ai/
├── backend/                    # NestJS (port 3000)
│   ├── src/auth/              # JWT authentication
│   ├── src/market/            # Market data
│   ├── src/decision-engine/   # Signal generation
│   ├── src/ml/                # ML client
│   └── src/websocket/         # Real-time updates
│
├── ml-service/                 # FastAPI (port 8001)
│   ├── models/                # AI models
│   ├── features/              # Technical indicators
│   ├── api/                   # Prediction endpoints
│   └── data/                  # DB connector
│
├── frontend/                   # Next.js (port 3000)
│   └── app/                   # Pages
│
└── database/
    └── schema.sql             # MySQL schema
```

---

## 🔑 Key Files

### Backend

- [App module](file:///d:/NEW_PRO/nepse-intellitrade-ai/backend/src/app.module.ts) - Main configuration
- [Signal generator](file:///d:/NEW_PRO/nepse-intellitrade-ai/backend/src/decision-engine/signal-generator.service.ts) - Core trading logic
- [Rules engine](file:///d:/NEW_PRO/nepse-intellitrade-ai/backend/src/decision-engine/rules-engine.service.ts) - Hard trading rules
- [Scoring service](file:///d:/NEW_PRO/nepse-intellitrade-ai/backend/src/decision-engine/scoring.service.ts) - Weighted scoring

### ML Service

- [Trend classifier](file:///d:/NEW_PRO/nepse-intellitrade-ai/ml-service/models/trend_classifier.py) - XGBoost model
- [Price projector](file:///d:/NEW_PRO/nepse-intellitrade-ai/ml-service/models/price_range_projector.py) - Monte Carlo
- [Smart money](file:///d:/NEW_PRO/nepse-intellitrade-ai/ml-service/models/smart_money_detector.py) - Clustering

### Database

- [Schema](file:///d:/NEW_PRO/nepse-intellitrade-ai/database/schema.sql) - Complete database structure

---

## ⚠️ What's Missing (To Complete)

1. **Data Scraping**: Need to build NEPSE scrapers
2. **Model Training**: Need historical data to train XGBoost
3. **Frontend Pages**: Stock analysis page, predictor, alerts
4. **Redis**: Caching layer for live data
5. **Testing**: Unit + integration tests

---

## 📝 Example Signal Output

```json
{
  "symbol": "NABIL",
  "signal": {
    "type": "BUY",
    "confidence": 78.5,
    "riskLevel": "MEDIUM",
    "tradePlan": {
      "entry": 1250.0,
      "stopLoss": 1220.0,
      "target1": 1310.0,
      "target2": 1350.0
    },
    "reasoning": "Strong floorsheet accumulation (score: 32.5). BULLISH trend (78% confidence). Market context: NEUTRAL. Strong volume confirmation.",
    "breakdown": {
      "trendScore": 78,
      "volumeScore": 72,
      "floorsheetScore": 85,
      "marketContextScore": 50,
      "fundamentalPenalty": -5
    }
  }
}
```

---

## 🎉 Success Criteria

The system is working when:

- ✅ ML service returns predictions for stocks
- ✅ Backend generates signals with confidence scores
- ✅ Every signal has stop-loss and targets
- ✅ WebSocket broadcasts real-time updates
- ✅ Frontend displays dashboard

---

For detailed documentation, see [walkthrough.md](file:///C:/Users/DGHub/.gemini/antigravity/brain/fb367c3e-8c5d-4d61-9ccf-b22ff8aeccc1/walkthrough.md)
