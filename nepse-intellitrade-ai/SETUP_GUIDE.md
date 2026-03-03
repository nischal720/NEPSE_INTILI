# 🚀 Complete Setup Guide - NEPSE IntelliTrade AI

## Step-by-Step Instructions to Run the Application

### ✅ Prerequisites Check

Before starting, ensure you have:

- ✅ Node.js 18+ installed (`node --version`)
- ✅ Python 3.9+ installed (`python --version`)
- ✅ MySQL 8.0+ installed and running
- ✅ npm installed (`npm --version`)

---

## 📦 Step 1: Database Setup

Open MySQL and create the database:

```bash
# Open MySQL
mysql -u root -p

# In MySQL prompt, run:
CREATE DATABASE nepse_intellitrade CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nepse_intellitrade;
SOURCE d:/NEW_PRO/nepse-intellitrade-ai/database/schema.sql;
EXIT;
```

---

## 🔧 Step 2: Backend Setup (NestJS)

Open a **new terminal** and run:

```bash
# Navigate to backend
cd d:/NEW_PRO/nepse-intellitrade-ai/backend

# Install dependencies (if not already installed)
npm install

# Create .env file
copy .env.example .env

# Edit .env file with your MySQL credentials
# Update these values:
# DATABASE_PASSWORD=your_mysql_password
# DATABASE_USER=root
# DATABASE_NAME=nepse_intellitrade

# Start the backend server
npm run start:dev
```

✅ **Backend should now be running on:** http://localhost:3000  
✅ **API available at:** http://localhost:3000/api

---

## 🤖 Step 3: ML Service Setup (Python/FastAPI)

Open a **new terminal** (keep backend running) and run:

```bash
# Navigate to ML service
cd d:/NEW_PRO/nepse-intellitrade-ai/ml-service

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (create manually if .env.example doesn't exist)
# Create a file named .env with:
DATABASE_HOST=localhost
DATABASE_PORT=3306
DATABASE_NAME=nepse_intellitrade
DATABASE_USER=root
DATABASE_PASSWORD=your_mysql_password

# Start the ML service
uvicorn main:app --reload --port 8001
```

✅ **ML Service should now be running on:** http://localhost:8001  
✅ **API docs available at:** http://localhost:8001/docs

---

## 🎨 Step 4: Frontend Setup (Next.js)

Open a **new terminal** (keep backend and ML service running) and run:

```bash
# Navigate to frontend
cd d:/NEW_PRO/nepse-intellitrade-ai/frontend

# Install dependencies (if not already installed)
npm install

# Create .env.local file (if needed)
# Create a file named .env.local with:
NEXT_PUBLIC_API_URL=http://localhost:3000/api

# Start the frontend
npm run dev
```

✅ **Frontend should now be running on:** http://localhost:3001

---

## 🎯 Step 5: Access the Application

Open your browser and visit:

### Main Pages:

- **🏠 Home Dashboard:** http://localhost:3001
- **📊 Market Overview:** http://localhost:3001/market
- **🎯 Trading Signals:** http://localhost:3001/signals
- **🤖 AI Predictor:** http://localhost:3001/predictor

### API Endpoints:

- **Backend API:** http://localhost:3000/api
- **ML Service Docs:** http://localhost:8001/docs

---

## 📊 Step 6: Populate Data (Important!)

The application needs data to display. Run the ML service scrapers:

```bash
# In the ML service terminal (or new terminal with venv activated)
cd d:/NEW_PRO/nepse-intellitrade-ai/ml-service

# Run the full system to scrape data and generate predictions
python run_full_system.py
```

This will:

- Scrape market data from NEPSE
- Scrape floorsheet data
- Generate ML predictions
- Create trading signals

---

## 🔄 Quick Start Summary

**Terminal 1 - Backend:**

```bash
cd d:/NEW_PRO/nepse-intellitrade-ai/backend
npm run start:dev
```

**Terminal 2 - ML Service:**

```bash
cd d:/NEW_PRO/nepse-intellitrade-ai/ml-service
venv\Scripts\activate
uvicorn main:app --reload --port 8001
```

**Terminal 3 - Frontend:**

```bash
cd d:/NEW_PRO/nepse-intellitrade-ai/frontend
npm run dev
```

**Terminal 4 - Data Scraper (run once or periodically):**

```bash
cd d:/NEW_PRO/nepse-intellitrade-ai/ml-service
venv\Scripts\activate
python run_full_system.py
```

---

## ✅ Verification Checklist

After starting all services, verify:

- [ ] Backend running: http://localhost:3000/api
- [ ] ML Service running: http://localhost:8001/docs
- [ ] Frontend running: http://localhost:3001
- [ ] Database has tables (check MySQL)
- [ ] Data scraped (check `market_data` table)
- [ ] Signals generated (check `trading_signals` table)

---

## 🐛 Troubleshooting

### Backend won't start

- Check MySQL is running
- Verify database credentials in `backend/.env`
- Ensure port 3000 is not in use

### ML Service won't start

- Activate virtual environment first
- Check Python version: `python --version` (should be 3.9+)
- Install dependencies: `pip install -r requirements.txt`
- Verify database credentials in `ml-service/.env`

### Frontend won't start

- Check Node.js version: `node --version` (should be 18+)
- Run `npm install` again
- Clear `.next` folder: `Remove-Item -Recurse -Force .next`
- Ensure port 3001 is not in use

### No data showing

- Run the scraper: `python run_full_system.py`
- Check database tables have data
- Verify backend can connect to database
- Check browser console for errors (F12)

---

## 📝 Environment Variables Summary

### Backend (.env)

```env
DATABASE_HOST=localhost
DATABASE_PORT=3306
DATABASE_NAME=nepse_intellitrade
DATABASE_USER=root
DATABASE_PASSWORD=your_password
ML_SERVICE_URL=http://localhost:8001
PORT=3000
```

### ML Service (.env)

```env
DATABASE_HOST=localhost
DATABASE_PORT=3306
DATABASE_NAME=nepse_intellitrade
DATABASE_USER=root
DATABASE_PASSWORD=your_password
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:3000/api
```

---

## 🎉 Success!

If all services are running and data is populated, you should see:

- Live NEPSE index on the home page
- Recent AI signals
- Top gainers and losers
- Sector performance data
- Ability to analyze stocks with AI

**No login required** - all features are accessible immediately!

---

## 📚 Additional Resources

- **Implementation Details:** See `walkthrough.md`
- **API Documentation:** http://localhost:8001/docs (FastAPI Swagger)
- **Database Schema:** `database/schema.sql`

For questions or issues, check the logs in each terminal window.
