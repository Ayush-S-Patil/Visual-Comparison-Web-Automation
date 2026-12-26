
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    test_case TEXT,
    browser TEXT,
    viewport TEXT,
    status TEXT
);

CREATE TABLE IF NOT EXISTS steps (
    run_id TEXT,
    step_number INTEGER,
    action TEXT,
    status TEXT,
    similarity REAL,
    diff_percent REAL,
    threshold REAL,
    reference_path TEXT,
    actual_path TEXT,
    annotated_path TEXT,
    algorithm_version TEXT,
    PRIMARY KEY (run_id, step_number)
);
