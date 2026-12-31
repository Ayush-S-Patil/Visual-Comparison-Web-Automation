import cv2
import numpy as np

# Load both images
reference = cv2.imread("reference.png") ##imread() loads img as numpy array
actual = cv2.imread("actual.png")

# Check images
if reference is None or actual is None:
    print("Image not found!")

elif reference.shape != actual.shape:
    print("SIZE_MISMATCH")

else:
    # Find differences
    difference = cv2.absdiff(reference, actual)

    # Convert to grayscale
    gray = cv2.cvtColor(difference, cv2.COLOR_BGR2GRAY)

    # Apply threshold
    _, mask = cv2.threshold(gray, 20, 255, cv2.THRESH_BINARY)

    # Calculate difference percentage
    diff_percent = np.count_nonzero(mask) / mask.size * 100

    # Display result
    if diff_percent <= 0.5:
        print("PASS")
    else:
        print("FAIL")

    print("Difference:", round(diff_percent, 2), "%")

    # Save difference image
    cv2.imwrite("difference.png", difference)
