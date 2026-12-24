-- Bluestock Mutual Fund Analytics: star schema (SQLite)

CREATE TABLE dim_fund (
    amfi_code           INTEGER PRIMARY KEY,
    fund_house          TEXT NOT NULL,
    scheme_name         TEXT NOT NULL,
    category            TEXT NOT NULL,
    sub_category        TEXT,
    plan                TEXT,
    launch_date         TEXT,
    benchmark           TEXT,
    expense_ratio_pct   REAL,
    exit_load_pct       REAL,
    min_sip_amount      INTEGER,
    min_lumpsum_amount  INTEGER,
    fund_manager        TEXT,
    risk_category       TEXT,
    sebi_category_code  TEXT
);

CREATE TABLE dim_date (
    date         TEXT PRIMARY KEY,      -- YYYY-MM-DD
    year         INTEGER NOT NULL,
    month        INTEGER NOT NULL,
    month_name   TEXT NOT NULL,
    quarter      INTEGER NOT NULL,
    day_of_week  TEXT NOT NULL,
    is_weekday   INTEGER NOT NULL       -- 1 = Mon-Fri, 0 = weekend
);

CREATE TABLE fact_nav (
    amfi_code        INTEGER NOT NULL,
    date             TEXT NOT NULL,
    nav              REAL NOT NULL CHECK (nav > 0),
    daily_return_pct REAL,
    PRIMARY KEY (amfi_code, date),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code),
    FOREIGN KEY (date) REFERENCES dim_date (date)
);

CREATE TABLE fact_transactions (
    tx_id              INTEGER PRIMARY KEY,
    investor_id        TEXT NOT NULL,
    transaction_date   TEXT NOT NULL,
    amfi_code          INTEGER NOT NULL,
    transaction_type   TEXT NOT NULL CHECK (transaction_type IN ('SIP', 'Lumpsum', 'Redemption')),
    amount_inr         INTEGER NOT NULL CHECK (amount_inr > 0),
    state              TEXT,
    city               TEXT,
    city_tier          TEXT,
    age_group          TEXT,
    gender             TEXT,
    annual_income_lakh REAL,
    payment_mode       TEXT,
    kyc_status         TEXT CHECK (kyc_status IN ('Verified', 'Pending')),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code),
    FOREIGN KEY (transaction_date) REFERENCES dim_date (date)
);

CREATE TABLE fact_performance (
    amfi_code                 INTEGER PRIMARY KEY,
    return_1yr_pct            REAL,
    return_3yr_pct            REAL,
    return_5yr_pct            REAL,
    benchmark_3yr_pct         REAL,
    alpha                     REAL,
    beta                      REAL,
    sharpe_ratio              REAL,
    sortino_ratio             REAL,
    std_dev_ann_pct           REAL,
    max_drawdown_pct          REAL,
    aum_crore                 INTEGER,
    expense_ratio_pct         REAL,
    morningstar_rating        INTEGER,
    risk_grade                TEXT,
    flag_negative_sharpe      INTEGER,
    flag_expense_out_of_range INTEGER,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE fact_aum (
    fund_house     TEXT NOT NULL,
    date           TEXT NOT NULL,
    aum_lakh_crore REAL,
    aum_crore      INTEGER,
    num_schemes    INTEGER,
    PRIMARY KEY (fund_house, date),
    FOREIGN KEY (date) REFERENCES dim_date (date)
);

CREATE TABLE fact_portfolio (
    holding_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code         INTEGER NOT NULL,
    stock_symbol      TEXT,
    stock_name        TEXT,
    sector            TEXT,
    weight_pct        REAL,
    market_value_cr   REAL,
    current_price_inr REAL,
    portfolio_date    TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE fact_sip_industry (
    month                     TEXT PRIMARY KEY,   -- YYYY-MM
    sip_inflow_crore          INTEGER,
    active_sip_accounts_crore REAL,
    new_sip_accounts_lakh     REAL,
    sip_aum_lakh_crore        REAL,
    yoy_growth_pct            REAL,
    month_start               TEXT
);

CREATE TABLE fact_category_inflows (
    month            TEXT NOT NULL,
    category         TEXT NOT NULL,
    net_inflow_crore REAL,
    month_start      TEXT,
    PRIMARY KEY (month, category)
);

CREATE TABLE fact_folio_count (
    month               TEXT PRIMARY KEY,
    total_folios_crore  REAL,
    equity_folios_crore REAL,
    debt_folios_crore   REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL,
    month_start         TEXT
);

CREATE TABLE fact_benchmark (
    index_name  TEXT NOT NULL,
    date        TEXT NOT NULL,
    close_value REAL NOT NULL,
    PRIMARY KEY (index_name, date),
    FOREIGN KEY (date) REFERENCES dim_date (date)
);

-- Indexes for faster queries
CREATE INDEX idx_nav_date        ON fact_nav (date);
CREATE INDEX idx_tx_fund         ON fact_transactions (amfi_code);
CREATE INDEX idx_tx_date         ON fact_transactions (transaction_date);
CREATE INDEX idx_tx_state        ON fact_transactions (state);
CREATE INDEX idx_portfolio_fund  ON fact_portfolio (amfi_code);