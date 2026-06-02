-- Database Schema for Bluestock Mutual Fund Capstone
-- SQLite Schema

-- ===========================
-- 1. NAV HISTORY TABLE
-- ===========================
CREATE TABLE IF NOT EXISTS nav_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    scheme_code INTEGER NOT NULL,
    fund_name TEXT NOT NULL,
    nav REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(date, scheme_code)
);

-- ===========================
-- 2. FUND MASTER TABLE
-- ===========================
CREATE TABLE IF NOT EXISTS fund_master (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scheme_code INTEGER UNIQUE NOT NULL,
    fund_name TEXT NOT NULL,
    fund_house TEXT,
    category TEXT,
    sub_category TEXT,
    aum_crore REAL,
    expense_ratio REAL,
    inception_date TEXT,
    risk_grade TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========================
-- 3. PERFORMANCE METRICS TABLE
-- ===========================
CREATE TABLE IF NOT EXISTS performance_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scheme_code INTEGER NOT NULL,
    fund_name TEXT NOT NULL,
    returns_1yr REAL,
    returns_3yr REAL,
    returns_5yr REAL,
    cagr_3yr REAL,
    sharpe_ratio REAL,
    beta REAL,
    var_95 REAL,
    max_drawdown REAL,
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (scheme_code) REFERENCES fund_master(scheme_code)
);

-- ===========================
-- 4. COHORT ANALYSIS TABLE
-- ===========================
CREATE TABLE IF NOT EXISTS cohort_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scheme_code INTEGER NOT NULL,
    fund_name TEXT NOT NULL,
    cohort TEXT,
    period TEXT,
    return_pct REAL,
    num_investors INTEGER,
    avg_investment REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (scheme_code) REFERENCES fund_master(scheme_code)
);

-- ===========================
-- 5. PORTFOLIO RECOMMENDATIONS TABLE
-- ===========================
CREATE TABLE IF NOT EXISTS portfolio_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portfolio_id TEXT UNIQUE NOT NULL,
    scheme_code_1 INTEGER NOT NULL,
    scheme_code_2 INTEGER NOT NULL,
    scheme_code_3 INTEGER NOT NULL,
    scheme_code_4 INTEGER NOT NULL,
    scheme_code_5 INTEGER NOT NULL,
    weight_1 REAL,
    weight_2 REAL,
    weight_3 REAL,
    weight_4 REAL,
    weight_5 REAL,
    expected_return REAL,
    portfolio_sharpe REAL,
    portfolio_std_dev REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========================
-- 6. INDEXES FOR PERFORMANCE
-- ===========================
CREATE INDEX IF NOT EXISTS idx_nav_history_date ON nav_history(date);
CREATE INDEX IF NOT EXISTS idx_nav_history_scheme ON nav_history(scheme_code);
CREATE INDEX IF NOT EXISTS idx_nav_history_fund ON nav_history(fund_name);
CREATE INDEX IF NOT EXISTS idx_fund_master_code ON fund_master(scheme_code);
CREATE INDEX IF NOT EXISTS idx_fund_master_category ON fund_master(category);
CREATE INDEX IF NOT EXISTS idx_fund_master_house ON fund_master(fund_house);
CREATE INDEX IF NOT EXISTS idx_performance_scheme ON performance_metrics(scheme_code);
