-- Phase 4: Elite NEPSE Features Database Schema

-- 1. Circuit Breaker Alerts
CREATE TABLE IF NOT EXISTS circuit_alerts (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    alert_date DATE NOT NULL,
    alert_time TIME,
    price DECIMAL(10, 2) NOT NULL,
    previous_close DECIMAL(10, 2) NOT NULL,
    change_amount DECIMAL(10, 2) NOT NULL,
    change_percent DECIMAL(5, 2) NOT NULL,
    limit_type ENUM('UPPER_CIRCUIT', 'LOWER_CIRCUIT', 'NEAR_UPPER', 'NEAR_LOWER') NOT NULL,
    volume BIGINT,
    buyer_count INT,
    seller_count INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, alert_date),
    INDEX idx_date (alert_date),
    INDEX idx_limit_type (limit_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. IPO Listings
CREATE TABLE IF NOT EXISTS ipo_listings (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL UNIQUE,
    company_name VARCHAR(200) NOT NULL,
    sector VARCHAR(100),
    ipo_open_date DATE,
    ipo_close_date DATE,
    issue_price DECIMAL(10, 2) NOT NULL,
    issue_size BIGINT,
    listing_date DATE,
    listing_price DECIMAL(10, 2),
    listing_premium DECIMAL(6, 2),
    oversubscription_ratio DECIMAL(10, 2),
    day1_return DECIMAL(6, 2),
    week1_return DECIMAL(6, 2),
    month1_return DECIMAL(6, 2),
    current_price DECIMAL(10, 2),
    allotment_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_listing_date (listing_date),
    INDEX idx_sector (sector)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Corporate Actions
CREATE TABLE IF NOT EXISTS corporate_actions (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    company_name VARCHAR(200),
    action_type ENUM('CASH_DIVIDEND', 'BONUS_SHARE', 'RIGHT_SHARE', 'STOCK_SPLIT', 'AGM', 'BOOK_CLOSURE') NOT NULL,
    announcement_date DATE NOT NULL,
    book_closure_date DATE,
    cash_dividend DECIMAL(10, 2),
    bonus_percent DECIMAL(5, 2),
    right_ratio VARCHAR(20),
    right_price DECIMAL(10, 2),
    split_ratio VARCHAR(20),
    fiscal_year VARCHAR(20),
    announcement_price DECIMAL(10, 2),
    price_7d_before DECIMAL(10, 2),
    price_7d_after DECIMAL(10, 2),
    avg_price_impact DECIMAL(6, 2),
    status ENUM('ANNOUNCED', 'UPCOMING', 'COMPLETED') DEFAULT 'ANNOUNCED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_date (announcement_date),
    INDEX idx_action_type (action_type),
    INDEX idx_book_closure (book_closure_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Broker Intelligence
CREATE TABLE IF NOT EXISTS broker_activity (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    broker_id VARCHAR(10) NOT NULL,
    broker_name VARCHAR(100),
    trade_date DATE NOT NULL,
    buy_quantity BIGINT DEFAULT 0,
    sell_quantity BIGINT DEFAULT 0,
    net_quantity BIGINT,
    buy_value DECIMAL(15, 2) DEFAULT 0,
    sell_value DECIMAL(15, 2) DEFAULT 0,
    net_value DECIMAL(15, 2),
    trade_count INT,
    avg_buy_price DECIMAL(10, 2),
    avg_sell_price DECIMAL(10, 2),
    position_type ENUM('ACCUMULATING', 'DISTRIBUTING', 'NEUTRAL'),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, trade_date),
    INDEX idx_broker_date (broker_id, trade_date),
    INDEX idx_date (trade_date),
    UNIQUE KEY unique_broker_stock_date (symbol, broker_id, trade_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Watchlists
CREATE TABLE IF NOT EXISTS watchlists (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    symbols JSON NOT NULL,
    sort_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Paper Trading
CREATE TABLE IF NOT EXISTS paper_trades (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20) NOT NULL,
    action ENUM('BUY', 'SELL') NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    total_amount DECIMAL(15, 2) NOT NULL,
    trade_date DATETIME NOT NULL,
    signal_id BIGINT,
    entry_price DECIMAL(10, 2),
    exit_price DECIMAL(10, 2),
    profit_loss DECIMAL(10, 2),
    profit_loss_percent DECIMAL(6, 2),
    status ENUM('OPEN', 'CLOSED') DEFAULT 'OPEN',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_date (trade_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. News Sentiment
CREATE TABLE IF NOT EXISTS news_sentiment (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    symbol VARCHAR(20),
    headline VARCHAR(500) NOT NULL,
    source VARCHAR(50),
    published_date DATETIME NOT NULL,
    sentiment_score DECIMAL(3, 2),
    sentiment_label ENUM('POSITIVE', 'NEGATIVE', 'NEUTRAL'),
    url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, published_date),
    INDEX idx_date (published_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. Market Statistics (for dashboard)
CREATE TABLE IF NOT EXISTS market_statistics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    stat_date DATE NOT NULL UNIQUE,
    total_turnover DECIMAL(15, 2),
    total_volume BIGINT,
    total_trades INT,
    advancers INT,
    decliners INT,
    unchanged INT,
    stocks_at_upper_circuit INT,
    stocks_at_lower_circuit INT,
    52week_high_count INT,
    52week_low_count INT,
    avg_market_pe DECIMAL(6, 2),
    market_cap DECIMAL(20, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_date (stat_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
