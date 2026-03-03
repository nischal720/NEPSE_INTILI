-- NEPSE IntelliTrade AI - MySQL Database Schema
-- This schema supports market data, floorsheet analysis, fundamentals, ML predictions, and trading signals

-- ============================================================================
-- 1. MARKET DATA TABLES
-- ============================================================================

-- Daily OHLCV data for all stocks
CREATE TABLE market_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    date DATE NOT NULL,
    open DECIMAL(10, 2),
    high DECIMAL(10, 2),
    low DECIMAL(10, 2),
    close DECIMAL(10, 2),
    volume BIGINT,
    ltp DECIMAL(10, 2),
    change_percent DECIMAL(6, 2),
    transactions INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_symbol_date (symbol, date),
    INDEX idx_market_data_symbol_date (symbol, date DESC),
    INDEX idx_market_data_date (date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Indices data (NEPSE, sectors)
CREATE TABLE index_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    index_name VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    value DECIMAL(10, 2),
    change_percent DECIMAL(6, 2),
    volume BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_index_date (index_name, date),
    INDEX idx_index_data_name_date (index_name, date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 2. FLOORSHEET DATA
-- ============================================================================

-- Raw floorsheet trades
CREATE TABLE floorsheet (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    contract_id BIGINT UNIQUE,
    symbol VARCHAR(20) NOT NULL,
    buyer_broker VARCHAR(10),
    seller_broker VARCHAR(10),
    quantity INT,
    rate DECIMAL(10, 2),
    amount DECIMAL(15, 2),
    trade_date DATE NOT NULL,
    trade_time TIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_floorsheet_symbol_date (symbol, trade_date DESC),
    INDEX idx_floorsheet_broker (buyer_broker, seller_broker),
    INDEX idx_floorsheet_date (trade_date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aggregated floorsheet intelligence (daily)
CREATE TABLE floorsheet_intelligence (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    date DATE NOT NULL,
    accumulation_score DECIMAL(5, 2),
    broker_concentration DECIMAL(5, 2),
    smart_money_signal VARCHAR(20),
    whale_activity_score DECIMAL(5, 2),
    whale_buy_ratio DECIMAL(5, 2),
    top_buyer_broker VARCHAR(10),
    top_seller_broker VARCHAR(10),
    top_buyer_quantity BIGINT,
    top_seller_quantity BIGINT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_symbol_date (symbol, date),
    INDEX idx_floorsheet_intel_symbol_date (symbol, date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 3. FUNDAMENTAL DATA
-- ============================================================================

-- Company fundamentals
CREATE TABLE fundamentals (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    fiscal_year VARCHAR(10),
    eps DECIMAL(10, 2),
    roe DECIMAL(6, 2),
    roa DECIMAL(6, 2),
    pb_ratio DECIMAL(6, 2),
    pe_ratio DECIMAL(6, 2),
    net_worth DECIMAL(15, 2),
    paid_up_capital DECIMAL(15, 2),
    dividend_percent DECIMAL(6, 2),
    book_value DECIMAL(10, 2),
    
    -- Generalized Fundamental Data
    unlocking_date DATE,
    public_shares BIGINT,
    promoter_shares BIGINT,
    graham_number DECIMAL(10, 2),
    peg_value DECIMAL(10, 2),
    growth_rate DECIMAL(10, 2),
    npl DECIMAL(5, 2), -- Non-Performing Loan (%)
    
    -- Flexible Sector Data (e.g., {"megawatt_capacity": 36, "cost_of_funds": 7.5})
    sector_details JSON,
    
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_symbol_year (symbol, fiscal_year),
    INDEX idx_fundamentals_symbol (symbol)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Company information
CREATE TABLE company_info (
    symbol VARCHAR(20) PRIMARY KEY,
    name VARCHAR(200),
    sector VARCHAR(50),
    isin VARCHAR(20),
    listing_date DATE,
    market_cap DECIMAL(15, 2),
    shares_outstanding BIGINT,
    email VARCHAR(100),
    website VARCHAR(200),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_company_sector (sector)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 4. NEWS & SENTIMENT
-- ============================================================================

CREATE TABLE news (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title TEXT,
    content TEXT,
    source VARCHAR(100),
    url TEXT,
    published_at TIMESTAMP,
    symbols JSON,
    sentiment VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_news_published (published_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 5. TECHNICAL INDICATORS
-- ============================================================================

CREATE TABLE technical_indicators (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    date DATE NOT NULL,
    ema_20 DECIMAL(10, 2),
    ema_50 DECIMAL(10, 2),
    ema_200 DECIMAL(10, 2),
    ema_slope DECIMAL(6, 4),
    rsi_14 DECIMAL(6, 2),
    macd DECIMAL(10, 4),
    macd_signal DECIMAL(10, 4),
    macd_histogram DECIMAL(10, 4),
    atr DECIMAL(10, 2),
    volume_ratio DECIMAL(6, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_symbol_date (symbol, date),
    INDEX idx_technical_symbol_date (symbol, date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 6. ML PREDICTIONS
-- ============================================================================

CREATE TABLE ml_predictions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    prediction_date DATE NOT NULL,
    model_version VARCHAR(20),
    trend_class VARCHAR(20),
    trend_confidence DECIMAL(5, 2),
    price_low_5d DECIMAL(10, 2),
    price_high_5d DECIMAL(10, 2),
    price_low_10d DECIMAL(10, 2),
    price_high_10d DECIMAL(10, 2),
    smart_money_signal VARCHAR(20),
    smart_money_confidence DECIMAL(5, 2),
    
    -- Chart Patterns (JSON)
    chart_patterns JSON,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_prediction (symbol, prediction_date, model_version),
    INDEX idx_ml_pred_symbol_date (symbol, prediction_date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 7. TRADING SIGNALS
-- ============================================================================

CREATE TABLE trading_signals (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    signal_date DATE NOT NULL,
    signal_type VARCHAR(20) NOT NULL,
    confidence DECIMAL(5, 2),
    risk_level VARCHAR(20),
    time_horizon VARCHAR(20),
    entry_price DECIMAL(10, 2),
    stop_loss DECIMAL(10, 2),
    target_1 DECIMAL(10, 2),
    target_2 DECIMAL(10, 2),
    reasoning TEXT,
    score_breakdown JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_signals_symbol_date (symbol, signal_date DESC),
    INDEX idx_signals_type_date (signal_type, signal_date DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 8. USER & AUTHENTICATION
-- ============================================================================

CREATE TABLE users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    role VARCHAR(20) DEFAULT 'FREE',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 9. ALERTS
-- ============================================================================

CREATE TABLE alerts (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT,
    symbol VARCHAR(20),
    alert_type VARCHAR(50),
    `condition` JSON,
    triggered BOOLEAN DEFAULT FALSE,
    triggered_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_alerts_user (user_id),
    INDEX idx_alerts_symbol (symbol),
    INDEX idx_alerts_triggered (triggered, is_active),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================================
-- 10. SCRAPER METADATA (Track scraping jobs)
-- ============================================================================

CREATE TABLE scraper_logs (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    scraper_type VARCHAR(50),
    status VARCHAR(20),
    records_scraped INT,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_scraper_logs_type_date (scraper_type, created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
