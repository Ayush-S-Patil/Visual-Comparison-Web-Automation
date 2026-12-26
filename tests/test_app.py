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


def test_changed_images(tmp_path):
    os.chdir(tmp_path)

    # Create baseline image (black).
    create_screenshot("demo/run001", "001-login.png")
    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    # Create changed image (white).
    os.makedirs("demo/run002", exist_ok=True)
    image = np.full((100, 100, 3), 255, dtype=np.uint8)
    cv2.imwrite("demo/run002/001-login.png", image)

    run_comparison("login", "chrome", "1366x768", "run002", "demo/run002")

    assert get_step_status("run002", 1) == "FAIL"


def test_size_mismatch(tmp_path):
    os.chdir(tmp_path)

    # Baseline image: 100 x 100.
    create_screenshot("demo/run001", "001-login.png")
    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    # Actual image: 200 x 200.
    os.makedirs("demo/run002", exist_ok=True)
    image = np.zeros((200, 200, 3), dtype=np.uint8)
    cv2.imwrite("demo/run002/001-login.png", image)

    run_comparison("login", "chrome", "1366x768", "run002", "demo/run002")

    assert get_step_status("run002", 1) == "SIZE_MISMATCH"


    def test_corrupt_image(tmp_path):
    os.chdir(tmp_path)

    # Create baseline.
    create_screenshot("demo/run001", "001-login.png")
    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    # Create an invalid image file.
    os.makedirs("demo/run002", exist_ok=True)

    with open("demo/run002/001-login.png", "w") as file:
        file.write("This is not a valid image")

    run_comparison("login", "chrome", "1366x768", "run002", "demo/run002")

    assert get_step_status("run002", 1) == "ERROR"


    def test_empty_image(tmp_path):
    os.chdir(tmp_path)

    # Create baseline.
    create_screenshot("demo/run001", "001-login.png")
    run_comparison("login", "chrome", "1366x768", "run001", "demo/run001")

    # Create an empty image file.
    os.makedirs("demo/run002", exist_ok=True)

    open("demo/run002/001-login.png", "w").close()

    run_comparison("login", "chrome", "1366x768", "run002", "demo/run002")

    assert get_step_status("run002", 1) == "ERROR"