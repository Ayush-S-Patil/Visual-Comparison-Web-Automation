# Visual Comparison for Web Automation
## Design Note

### 1. Comparison Approach

The project uses a combination of **pixel-level difference and Structural Similarity Index (SSIM)** to compare the current screenshot with its reference screenshot.

Both methods are used because pixel difference identifies changed areas, while SSIM evaluates overall visual similarity.

### 2. Pixel Difference

OpenCV's `cv2.absdiff()` calculates the absolute difference between corresponding pixels of the reference and actual images.

The resulting difference image is converted into grayscale using `cv2.cvtColor()`. A threshold of **20** is applied using `cv2.threshold()`:

- Pixel differences greater than 20 are treated as changes.
- Differences of 20 or below are ignored as minor variations.

A binary mask is generated, where white pixels represent detected changes and black pixels represent unchanged areas.

The percentage of changed pixels is calculated as:

`diff_percent = (changed pixels / total pixels) × 100`

### 3. Structural Similarity (SSIM)

Pixel difference alone may detect small rendering variations that do not significantly affect the appearance of a webpage.

To improve comparison, the project uses SSIM from `skimage.metrics`.

SSIM evaluates structural similarity using image brightness, contrast and structure. Its score is generally between -1 and 1, where 1 represents identical images.

For very small images (below 7 pixels in either dimension), a fallback similarity calculation based on the difference percentage is used.

### 4. Default Threshold Selection

The following initial default values are used:

| Parameter | Default | Purpose |
|---|---:|---|
| Pixel intensity cutoff | 20 | Ignore minor pixel-level noise |
| Maximum changed pixel percentage | 0.5% | Limit the allowed changed area |
| Minimum SSIM score | 0.98 | Require high structural similarity |

These values were selected as practical starting points to tolerate minor rendering variations while detecting meaningful visual changes.

The comparison passes only when both conditions are satisfied:

- `diff_percent <= 0.5`
- `similarity >= 0.98`

Otherwise, the screenshot is marked as `FAIL`.

These thresholds are configurable starting values and can be adjusted after testing against identical screenshots, minor rendering variations and screenshots containing actual UI changes.

### 5. Dynamic Content Handling

Certain webpage regions, such as advertisements, clocks and loading animations, may change between runs without indicating a genuine UI problem.

The implementation supports configurable ignore regions. Before comparison, the corresponding area from the reference image is copied into the actual image. This prevents changes inside those regions from affecting the comparison.

### 6. Result and Annotation

The comparison returns the status, similarity score, difference percentage and difference mask.

The mask is also used to identify changed areas. OpenCV's contour detection and bounding rectangles highlight those areas in an annotated copy of the actual screenshot.

Original screenshots and reference images are not modified on disk.

### Conclusion

Combining pixel difference with SSIM provides both localized change detection and an overall structural similarity measurement. This approach helps identify meaningful visual changes while reducing failures caused by minor rendering noise.
