# Design Document – Visual Comparison for Web Automation

## 1. Introduction

The purpose of this project is to compare website screenshots from different test runs and identify unexpected visual changes.

The system uses reference screenshots (baselines) to compare against newly provided screenshots.

The project focuses only on screenshot comparison logic. Browser automation and screenshot capturing are outside its scope.

## 2. System Workflow

The system follows two main workflows.

### First Run – Baseline Creation

1. Receive screenshots from the input folder.
2. Check whether a baseline already exists for the given test case, browser and viewport.
3. If no baseline exists, copy the screenshots into the baseline folder.
4. Mark each step as `BASELINE_CREATED`.
5. Store the results in the SQLite database.

### Later Runs – Screenshot Comparison

1. Receive screenshots from a new test run.
2. Find the corresponding reference screenshots.
3. Match screenshots using their step numbers.
4. Check whether the screenshot dimensions are the same.
5. Calculate pixel differences and structural similarity.
6. Determine the comparison status.
7. Generate annotated images showing detected changes.
8. Store the results in the database.

## 3. Image Comparison Approach

The project uses two techniques to compare images.

### A. Pixel Difference

OpenCV's `cv2.absdiff()` calculates the absolute difference between corresponding pixels of the reference and actual images.

The difference image is converted into grayscale.

A threshold of 20 is applied to reduce small pixel-level noise.

Pixels with differences above this value are considered changed pixels.

The difference percentage is calculated using:

```python
diff_percent = (changed_pixels / total_pixels) * 100
```

### B. Structural Similarity Index (SSIM)

SSIM measures the structural similarity between two images.

It considers changes in image structure, luminance and contrast.

The similarity score ranges from -1 to 1, where values closer to 1 indicate greater similarity.

The project uses SSIM along with pixel difference to decide the final comparison status.

## 4. PASS and FAIL Conditions

The comparison uses the following conditions:

- `PASS`: Difference percentage is less than or equal to the configured threshold and SSIM is at least 0.98.
- `FAIL`: Either the difference percentage exceeds the threshold or SSIM is below 0.98.
- `SIZE_MISMATCH`: Reference and actual image dimensions are different.
- `ERROR`: An image is missing, empty, invalid or too large to process.

The current default difference threshold is 0.5%.

## 5. Change Annotation

When a visual difference is detected:

1. A binary difference mask is generated.
2. OpenCV identifies changed regions using contours.
3. Rectangles are drawn around the detected regions.
4. The annotated image is saved separately.

The original reference and actual screenshots are not modified.

## 6. Step Matching

Screenshots use the following naming format:

```text
<step-number>-<action-name>.png
```

For example:

```text
001-login.png
002-dashboard.png
003-profile.png
```

The system uses step numbers to match screenshots between runs.

The following statuses are used:

| Status | Description |
|---|---|
| `PASS` | Screenshot comparison passed |
| `FAIL` | Visual difference or action mismatch detected |
| `BASELINE_CREATED` | First reference screenshot created |
| `NEW_STEP` | A step exists only in the actual run |
| `MISSING_STEP` | A reference step is missing in the actual run |
| `SIZE_MISMATCH` | Image dimensions do not match |
| `ERROR` | An image processing error occurred |

## 7. Database Design

SQLite is used to store comparison results.

Two tables are maintained:

**runs:** Stores the overall result of each test run, including run ID, test case, browser, viewport and status.

**steps:** Stores individual screenshot comparison results, including step number, action, similarity, difference percentage, threshold and image paths.

A composite primary key `(run_id, step_number)` is used in the steps table.

SQLite UPSERT is used to update existing records when the same run is executed again.

The algorithm version is also stored with each step result.

## 8. Technologies Used

- Python – Main programming language
- OpenCV – Image processing and difference detection
- NumPy – Pixel calculations
- Scikit-image – SSIM calculation
- SQLite – Result storage
- Pytest – Unit testing

## 9. Limitations

- Screenshot capturing and browser automation are not included.
- Dynamic content handling is currently basic and requires configured ignore coordinates.
- Baseline versioning and explicit baseline promotion are not yet implemented.
- Simultaneous baseline creation is not currently protected against race conditions.
- The current comparison uses fixed SSIM and pixel-difference settings.

## 10. Conclusion

The project provides a simple screenshot comparison system that identifies visual differences between reference and actual screenshots.

It combines pixel-level difference detection with structural similarity, generates annotated images and stores comparison results using SQLite.