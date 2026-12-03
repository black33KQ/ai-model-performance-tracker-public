-- SQLite Schema for AI Model Performance Tracking

CREATE TABLE IF NOT EXISTS models (
    model_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    vendor TEXT NOT NULL,
    tier TEXT DEFAULT '旗舰',
    release_date TEXT,
    context_window INTEGER,
    input_price_per_m REAL,
    output_price_per_m REAL,
    default_thinking TEXT
);

CREATE TABLE IF NOT EXISTS benchmarks (
    bench_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    benchmark_type TEXT NOT NULL,
    credibility TEXT NOT NULL,
    url TEXT,
    data_source_type TEXT
);

CREATE TABLE IF NOT EXISTS benchmark_records (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_date TEXT NOT NULL,
    bench_id TEXT NOT NULL,
    model_id TEXT,
    model_raw_name TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    metric_value REAL NOT NULL,
    rank INTEGER,
    thinking_effort TEXT,
    cost_per_task REAL,
    raw_details TEXT,
    FOREIGN KEY(bench_id) REFERENCES benchmarks(bench_id),
    FOREIGN KEY(model_id) REFERENCES models(model_id)
);

CREATE TABLE IF NOT EXISTS fetch_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    bench_id TEXT NOT NULL,
    fetch_time TEXT NOT NULL,
    status TEXT NOT NULL,
    method_used TEXT,
    error_message TEXT,
    records_count INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_records_bench ON benchmark_records(bench_id);
CREATE INDEX IF NOT EXISTS idx_records_model ON benchmark_records(model_id);
CREATE INDEX IF NOT EXISTS idx_records_date ON benchmark_records(snapshot_date);
