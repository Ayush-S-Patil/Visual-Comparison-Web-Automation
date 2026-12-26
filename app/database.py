import sqlite3

ALGORITHM_VERSION = "1.0"


def connect():
    return sqlite3.connect("results.db")


def create_tables():

    db = connect()

    db.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            run_id TEXT PRIMARY KEY,
            test_case TEXT,
            browser TEXT,
            viewport TEXT,
            status TEXT
        )
    """)

    db.execute("""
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
        )
    """)

    db.commit()
    db.close()


def save_run(run_id, test_case, browser, viewport, status):

    db = connect()
    # matches like tuples or parameterized query
    # for ex on conflict it updates if result is changed for a run id, exclulded keyword for upsert
    db.execute(
        """
        INSERT INTO runs
        VALUES (?, ?, ?, ?, ?) 
        ON CONFLICT(run_id) DO UPDATE SET 
            test_case = excluded.test_case,
            browser = excluded.browser,
            viewport = excluded.viewport,
            status = excluded.status
    """,
        (run_id, test_case, browser, viewport, status),
    )
    # the abv values are used in the params
    db.commit()
    db.close()


def save_step(run_id, step):

    db = connect()

    db.execute(
        """
        INSERT INTO steps
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(run_id, step_number) DO UPDATE SET
            action = excluded.action,
            status = excluded.status,
            similarity = excluded.similarity,
            diff_percent = excluded.diff_percent,
            threshold = excluded.threshold,
            reference_path = excluded.reference_path,
            actual_path = excluded.actual_path,
            annotated_path = excluded.annotated_path,
            algorithm_version = excluded.algorithm_version
    """,
        (
            run_id,
            step["step_number"],
            step["action"],
            step["status"],
            step.get("similarity"),
            step.get("diff_percent"),
            step.get("threshold"),
            step.get("reference_path"),
            step.get("actual_path"),
            step.get("annotated_path"),
            ALGORITHM_VERSION,
        ),
    )

    db.commit()
    db.close()
