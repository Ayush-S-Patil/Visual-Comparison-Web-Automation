import os

import cv2
import numpy as np
from skimage.metrics import structural_similarity


def load_image(path):

    # Check if image exists and is valid.
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        raise ValueError("Image is missing or empty")

    if os.path.getsize(path) > 100 * 1024 * 1024:
        raise ValueError("Image is too large")

    image = cv2.imread(path)

    if image is None:
        raise ValueError("Invalid image")

    return image


def compare_images(reference, actual, threshold=0.5, ignore=None):

    # Check image sizes.
    if reference.shape != actual.shape:
        return {"status": "SIZE_MISMATCH"}

    actual = actual.copy()

    # Ignore selected areas like clocks or ads.
    if ignore:
        for x, y, w, h in ignore:
            if (
                x >= 0
                and y >= 0
                and w > 0
                and h > 0
                and x + w <= actual.shape[1]
                and y + h <= actual.shape[0]
            ):
                actual[y : y + h, x : x + w] = reference[y : y + h, x : x + w]

    # Find differences between images.
    difference = cv2.absdiff(reference, actual)
    gray = cv2.cvtColor(difference, cv2.COLOR_BGR2GRAY)

    _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)

    diff_percent = np.count_nonzero(mask) / mask.size * 100

    # Calculate similarity.
    if reference.shape[0] < 7 or reference.shape[1] < 7:
        similarity = 1 - diff_percent / 100
    else:
        similarity = structural_similarity(
            reference, actual, channel_axis=2, data_range=255
        )

    # Decide the result.
    if diff_percent <= threshold and similarity >= 0.98:
        status = "PASS"
    else:
        status = "FAIL"

    return {
        "status": status,
        "similarity": round(float(similarity), 4),
        "diff_percent": round(float(diff_percent), 2),
        "mask": mask,
    }


def save_annotated_image(actual, mask, output_path):

    result = actual.copy()

    # Find changed areas.
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Draw rectangles around changed areas.
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(result, (x, y), (x + w, y + h), (0, 0, 255), 2)

    # Create folder and save image.
    folder = os.path.dirname(output_path)

    if folder:
        os.makedirs(folder, exist_ok=True)

    if not cv2.imwrite(output_path, result):
        raise ValueError("Could not save annotated image")
