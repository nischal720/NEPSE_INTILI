# NEPSE IntelliTrade AI - ML Service

Python-based machine learning service for trend classification, price projection, and smart money detection.

## Features

- **Trend Classification**: XGBoost model for predicting BULLISH/SIDEWAYS/BEARISH trends
- **Price Range Projection**: Monte Carlo simulation for probable price ranges
- **Smart Money Detection**: Clustering and anomaly detection for floorsheet analysis

## Tech Stack

- FastAPI
- scikit-learn
- XGBoost
- NumPy/Pandas
- PostgreSQL connector

## Setup

```bash
pip install -r requirements.txt
```

## Running

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

## API Endpoints

- `POST /api/ml/predict/trend` - Trend classification
- `POST /api/ml/predict/price-range` - Price range projection
- `POST /api/ml/predict/smart-money` - Smart money detection
- `POST /api/ml/train` - Trigger model retraining
