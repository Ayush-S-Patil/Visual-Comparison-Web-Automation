# Visual Comparison for Web Automation

A simple Python-based visual comparison tool that compares website screenshots against reference images (baselines) and detects visual changes.

The project helps identify unexpected UI changes by calculating pixel differences and structural similarity between screenshots.

---

## Project Overview

The main purpose of this project is to compare screenshots captured during different test runs.

The first run creates reference screenshots (baseline). Future runs compare their screenshots against these references and identify visual differences.

**How it works:**

1. The first run stores screenshots as reference images.
2. Later runs compare new screenshots with the reference images.
3. The tool calculates image similarity and pixel difference.
4. Changed areas are highlighted with red rectangles.
5. Comparison results are stored in an SQLite database.

---

## Features

- **Baseline Creation:** Stores screenshots from the first run as reference images.
- **Image Comparison:** Uses OpenCV to detect pixel-level differences.
- **Similarity Calculation:** Uses Structural Similarity Index (SSIM).
- **Change Detection:** Identifies changed areas in screenshots.
- **Annotated Images:** Highlights detected changes using red rectangles.
- **Database Storage:** Stores run-level and step-level comparison results.
- **Duplicate Prevention:** Uses SQLite UPSERT to update existing records.
- **Error Handling:** Handles missing, empty, invalid and oversized images.
- **Step Tracking:** Identifies new, missing and changed screenshot steps.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Image processing and pixel comparison |
| NumPy | Image difference calculations |
| Scikit-image | Structural similarity calculation |
| SQLite | Store comparison results |
| Pytest | Unit testing |

---

## Project Structure

```text
visual_comparision/
│
├── app/
│   ├── __init__.py
│   ├── baseline.py
│   ├── comparator.py
│   └── database.py
│
├── tests/
│   └── test_app.py
│
├── demo/
│   ├── run001/
│   └── run002/
│
├── baselines/
│
├── annotated/
│
├── migrations/
│   └── 001_initial.sql
│
├── main.py
├── requirements.txt
├── README.md
├── design.md
└── results.db
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone <https://github.com/Ayush-S-Patil/Visual-Comparison-Web-Automation.git>
cd visual_comparision
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the virtual environment

**Ubuntu / Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🚀 How to Use

### Step 1: Prepare screenshots

Place your screenshots inside a run folder.

Example:

```text
demo/
├── run001/
│   ├── 001-login.png
│   ├── 002-dashboard.png
│   └── 003-profile.png
│
└── run002/
    ├── 001-login.png
    ├── 002-dashboard.png
    └── 003-profile.png
```

Screenshot names follow this format:

```text
<step-number>-<action-name>.png
```

For example:

- `001-login.png`
- `002-dashboard.png`
- `003-profile.png`

### Step 2: Create the baseline

Run the program for the first time:

```bash
python main.py login chrome 1366x768 run001 demo/run001
```

The screenshots are copied into the baseline folder.

The first run is marked as:

```text
BASELINE_CREATED
```

### Step 3: Compare new screenshots

Run the program again using a new run ID:

```bash
python main.py login chrome 1366x768 run002 demo/run002
```

The new screenshots are compared against the existing baseline.

### Step 4: View comparison results

The program reports the overall comparison status.

Possible statuses include:

| Status | Meaning |
|---|---|
| `PASS` | Screenshot comparison passed |
| `FAIL` | Visual difference detected |
| `BASELINE_CREATED` | Reference screenshots created |
| `NEW_STEP` | A new screenshot step was found |
| `MISSING_STEP` | A reference step is missing |
| `SIZE_MISMATCH` | Screenshot dimensions differ |
| `ERROR` | An image could not be processed |

Annotated screenshots are saved in the `annotated/` directory.

---

## Database

The project uses SQLite to store comparison results in:

```text
results.db
```

It contains two main tables:

### 1. runs

Stores information about each complete comparison run.

- Run ID
- Test case
- Browser
- Viewport
- Overall status

### 2. steps

Stores information about individual screenshot comparisons.

- Run ID
- Step number
- Action
- Comparison status
- Similarity score
- Difference percentage
- Threshold
- Reference image path
- Actual image path
- Annotated image path
- Algorithm version

---

## Running Tests

Run the unit tests using:

```bash
pytest -v
```

The tests check basic image comparison functionality, including:

- Identical images
- Different images
- Different image dimensions

---

## Comparison Method

The project uses two image comparison techniques:

**1. Pixel Difference**

OpenCV's `absdiff()` calculates the difference between corresponding pixels in two images.

A threshold is applied to identify changed pixels, and the percentage of changed pixels is calculated.

**2. Structural Similarity (SSIM)**

SSIM measures structural similarity between two images. It helps evaluate visual changes beyond individual pixel differences.

Both measurements are used to determine whether a screenshot passes or fails the comparison.

---

## Project Scope

This project focuses only on screenshot comparison logic.

It does not perform browser automation, capture screenshots, or upload images. Screenshots are provided as input through folders.

---

## Author

**Ayush Patil**

Visual Comparison for Web Automation
