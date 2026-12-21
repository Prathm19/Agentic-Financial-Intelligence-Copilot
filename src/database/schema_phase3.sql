-- =====================================================
-- PHASE 3: FINANCIAL DATABASE
-- =====================================================

-- 1. Financial reporting periods

CREATE TABLE IF NOT EXISTS financial_periods (
    id BIGSERIAL PRIMARY KEY,

    company_id INTEGER NOT NULL
        REFERENCES companies(id),

    financial_year VARCHAR(20) NOT NULL,

    reporting_scope VARCHAR(30) NOT NULL,

    currency VARCHAR(10) DEFAULT 'INR',

    start_date DATE,

    end_date DATE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(company_id, financial_year, reporting_scope)
);


-- 2. Financial metric definitions

CREATE TABLE IF NOT EXISTS financial_metrics (
    id BIGSERIAL PRIMARY KEY,

    metric_code VARCHAR(150) UNIQUE NOT NULL,

    metric_name VARCHAR(200) NOT NULL,

    category VARCHAR(50),

    description TEXT,

    is_bank_specific BOOLEAN DEFAULT FALSE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- 3. Financial values

CREATE TABLE IF NOT EXISTS financial_values (
    id BIGSERIAL PRIMARY KEY,

    period_id BIGINT NOT NULL
        REFERENCES financial_periods(id),

    metric_id BIGINT NOT NULL
        REFERENCES financial_metrics(id),

    statement_type VARCHAR(50) NOT NULL,

    value NUMERIC(24, 6) NOT NULL,

    unit VARCHAR(50),

    reporting_basis VARCHAR(50),

    source_file TEXT,

    source_page VARCHAR(100),

    extraction_method VARCHAR(100),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(period_id, metric_id, statement_type)
);


-- 4. Financial data ingestion history

CREATE TABLE IF NOT EXISTS ingestion_runs (
    id BIGSERIAL PRIMARY KEY,

    source_file TEXT,

    total_records INTEGER DEFAULT 0,

    inserted_records INTEGER DEFAULT 0,

    updated_records INTEGER DEFAULT 0,

    failed_records INTEGER DEFAULT 0,

    status VARCHAR(30),

    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    completed_at TIMESTAMP
);


-- 5. Indexes

CREATE INDEX IF NOT EXISTS idx_period_company
ON financial_periods(company_id);

CREATE INDEX IF NOT EXISTS idx_period_year
ON financial_periods(financial_year);

CREATE INDEX IF NOT EXISTS idx_financial_values_period
ON financial_values(period_id);

CREATE INDEX IF NOT EXISTS idx_financial_values_metric
ON financial_values(metric_id);

CREATE INDEX IF NOT EXISTS idx_financial_values_statement
ON financial_values(statement_type);