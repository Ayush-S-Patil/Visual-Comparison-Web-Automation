import os
import sqlite3

import cv2
import numpy as np

# Add the project folder to Python's import path.
from main import run_comparison


def create_screenshot(folder, filename):
    """Create a simple black screenshot for testing."""
    os.makedirs(folder, exist_ok=True)

    image = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.imwrite(os.path.join(folder, filename), image)


def get_step_status(run_id, step_number):
    """Get the status of a step from the database."""
    db = sqlite3.connect("results.db")

    result = db.execute(
        "SELECT status FROM steps WHERE run_id = ? AND step_number = ?",
        (run_id, step_number),
    ).fetchone()

    db.close()

    return result[0] if result else None


def test_new_step(tmp_path):
    os.chdir(tmp_path)

    # First run creates a baseline with one screenshot.
    create_screenshot("demo/run001", "001-login.png")

    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    # Second run contains an additional screenshot.
    create_screenshot("demo/run002", "001-login.png")
    create_screenshot("demo/run002", "002-dashboard.png")

    run_comparison("login", "chrome", "1366x768", "run002", "demo/run002")

    assert get_step_status("run002", 2) == "NEW_STEP"


def test_missing_step(tmp_path):
    os.chdir(tmp_path)

    # First run creates a baseline with two screenshots.
    create_screenshot("demo/run001", "001-login.png")
    create_screenshot("demo/run001", "002-dashboard.png")

    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    # Second run contains only one screenshot.
    create_screenshot("demo/run002", "001-login.png")

    run_comparison("login", "chrome", "1366x768", "run002", "demo/run002")

    assert get_step_status("run002", 2) == "MISSING_STEP"


def test_baseline_creation(tmp_path):
    os.chdir(tmp_path)

    create_screenshot("demo/run001", "001-login.png")

    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    assert get_step_status("run001", 1) == "BASELINE_CREATED"


def test_identical_images(tmp_path):
    os.chdir(tmp_path)

    # First run creates the baseline.
    create_screenshot("demo/run001", "001-login.png")
    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    # Second run has the same screenshot.
    create_screenshot("demo/run002", "001-login.png")
    run_comparison("login", "chrome", "1366x768", "run002", "demo/run002")

    assert get_step_status("run002", 1) == "PASS"
