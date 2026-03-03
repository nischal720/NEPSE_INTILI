# 🌐 NEPSE Data Scraping Guide

## Overview

The system now includes real-time data scraping from Nepal Stock Exchange (NEPSE) official API.

## What Gets Scraped

### 1. Market Data (Every 2 minutes)

- Live stock prices (OHLCV)
- Last Traded Price (LTP)
- Volume and transactions
- Percentage change

**Source**: `https://www.nepalstock.com/api/nots/nepse-data/today-price`

### 2. Floorsheet Data (Every 5 minutes)

- Broker trades (buyer/seller)
- Contract details
- Trade quantity and rate
- Smart money intelligence calculation

**Source**: `https://www.nepalstock.com/api/nots/nepse-data/floorsheet`

### 3. Technical Indicators (Every 10 minutes)

- EMA (20, 50, 200)
- RSI (14)
- MACD with histogram
- ATR (volatility)
- Volume ratios

## Running the Scraper

### Option 1: Manual Run

```bash
cd ml-service

# Scrape market data once
python -m scrapers.nepse_scraper

# Scrape floorsheet once
python -m scrapers.floorsheet_scraper

# Calculate indicators
python -m jobs.calculate_indicators
```

### Option 2: Automated Scheduler

```bash
cd ml-service
python scheduler.py
```

This runs continuously and scrapes data at regular intervals.

### Option 3: Docker (Background Service)

Add to `docker-compose.yml`:

```yaml
scraper:
  build:
    context: ./ml-service
  command: python scheduler.py
  depends_on:
    - mysql
  environment:
    DATABASE_HOST: mysql
    DATABASE_PORT: 3306
    DATABASE_NAME: nepse_intellitrade
    DATABASE_USER: root
    DATABASE_PASSWORD: password
```

## Data Flow

```
NEPSE API → Scraper → MySQL Database → Technical Indicators → ML Models → Trading Signals
```

## Verify Data

```sql
-- Check market data
SELECT COUNT(*), MAX(date) FROM market_data;

-- Check floorsheet
SELECT COUNT(*), MAX(trade_date) FROM floorsheet;

-- Check technical indicators
SELECT COUNT(*), MAX(date) FROM technical_indicators;

-- Check intelligence
SELECT * FROM floorsheet_intelligence ORDER BY date DESC LIMIT 10;
```

## Testing

After running the scraper for a few minutes:

```bash
# Test if data is available
curl http://localhost:8001/api/ml/predict/trend -X POST \
  -H "Content-Type: application/json" \
  -d '{"symbol":"NABIL"}'

# Test backend signal generation
curl http://localhost:3000/api/signals/analyze/NABIL
```

## Customization

Edit `scheduler.py` to change scraping intervals:

```python
# Market data every 1 minute instead of 2
schedule.every(1).minutes.do(scrape_market_data)

# Floorsheet every 3 minutes instead of 5
schedule.every(3).minutes.do(scrape_floorsheet)
```

## Notes

- NEPSE API is publicly accessible (no authentication required)
- Scraping is done during trading hours (11:00 AM - 3:00 PM NPT)
- Data is automatically deduplicated using `ON DUPLICATE KEY UPDATE`
- Failed scrapes are logged but don't stop the scheduler

## Next Steps

Once data is populated (after ~15 minutes of scraping):

1. Train ML models with real data
2. Test stock analysis in frontend
3. Enable live WebSocket updates
