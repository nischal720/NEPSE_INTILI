---
description: How to run the complete ML service for NEPSE predictions
---

# Running NEPSE IntelliTrade AI ML Service

## Prerequisites

1. Activate virtual environment: `.\venv\Scripts\activate`
2. Install dependencies: `pip install -r requirements.txt`

---

## Step-by-Step Execution

### 1. Data Initialization (Run Once)

```powershell
# Scrape company information
.\venv\Scripts\python.exe -c "from scrapers.company_scraper import CompanyScraper; CompanyScraper().run()"

# Fetch historical data (required for first-time training)
.\venv\Scripts\python.exe -c "from scrapers.historical_scraper import HistoricalScraper; HistoricalScraper().run_for_all_symbols()"
```

### 2. Daily Data Collection (After Market Close)

```powershell
# Scrape today's market data
.\venv\Scripts\python.exe -c "from scrapers.nepse_scraper import NepseScraper; NepseScraper().run()"

# Scrape floorsheet data
.\venv\Scripts\python.exe -c "from scrapers.floorsheet_scraper import FloorsheetScraper; FloorsheetScraper().run()"

# Backfill intelligence for historical floorsheet
.\venv\Scripts\python.exe backfill_intelligence.py
```

### 3. Model Training & Signal Generation

```powershell
# Train the Ensemble models (XGBoost + LSTM + RF)
.\venv\Scripts\python.exe train_models.py

# Generate AI predictions using trained models
.\venv\Scripts\python.exe generate_predictions.py

# Generate final 10/10 Trading Signals
.\venv\Scripts\python.exe -c "from signal_generator import SignalGenerator; SignalGenerator().run_all()"
```

---

## 🤖 Automated Scheduler (Preferred)

Recommended for daily use as it handles the pipeline automatically:

```powershell
.\venv\Scripts\python.exe scheduler.py
```

---

## Troubleshooting

| Issue                 | Solution                                                                                      |
| --------------------- | --------------------------------------------------------------------------------------------- |
| `AttributeError`      | Ensure you are using the method names listed above (e.g., `run()` or `run_for_all_symbols()`) |
| `numpy` binary error  | Ensure you are running with `.\venv\Scripts\python.exe`                                       |
| `Database connection` | Check your `.env` file credentials                                                            |

---

## Quick Start (All-in-One)

```powershell
cd d:\NEW_PRO\nepse-intellitrade-ai\ml-service
.\venv\Scripts\activate

# Fetch fresh data and generate signals
python -c "
from scrapers.nepse_scraper import NepseScraper
from scrapers.floorsheet_scraper import FloorsheetScraper
from signal_generator import SignalGenerator

print('Fetching market data...')
NepseScraper().scrape_all()

print('Fetching floorsheet...')
FloorsheetScraper().scrape_today()

print('Generating signals...')
sg = SignalGenerator()
signals = sg.run_all()

print(f'\nGenerated {len(signals)} signals')
print('\nTop BUY Signals:')
for s in [x for x in signals if 'BUY' in x['signal_type']][:5]:
    print(f\"  {s['symbol']}: {s['signal_type']} - {s['confidence']:.0f}% confidence\")
"
```
