import os

import cv2
import numpy as np

PIXEL_THRESHOLD = 40  # colour difference that counts as "different"
MATCH_TOLERANCE = 0.02  # max share of differing pixels for "same element"
SCROLLBAR_WIDTH = 20  # right strip to ignore (use 0 for no scrollbar)
MIN_SIDE = 6  # smaller specks are noise
PAD = 3  # margin around each element


def load_image(path):
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        raise ValueError("Image is missing or empty")
    if os.path.getsize(path) > 100 * 1024 * 1024:
        raise ValueError("Image is larger than 100 MB")
    image = cv2.imread(path)
    if image is None:
        raise ValueError("Invalid image")
    return image


def find_elements(image, ignore):
    """Return boxes (x, y, w, h) around words, icons, buttons and pictures."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 30, 90)
    if SCROLLBAR_WIDTH:
        edges[:, -SCROLLBAR_WIDTH:] = 0
    for x, y, w, h in ignore:
        edges[y : y + h, x : x + w] = 0
    # Join letters into words / short phrases, without joining separate rows.
    joined = cv2.dilate(edges, np.ones((3, 11), np.uint8))
    contours, _ = cv2.findContours(joined, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        # Skip specks and huge container outlines (cards, page sections).
        if w < MIN_SIDE or h < MIN_SIDE or (w > image.shape[1] * 0.6 and h > 100):
            continue
        boxes.append((x, y, w, h))
    # Drop boxes that sit completely inside another box.
    boxes.sort(key=lambda b: b[2] * b[3], reverse=True)
    kept = []
    for b in boxes:
        if not any(inside(b, k) for k in kept):
            kept.append(b)
    return kept


def inside(a, b):
    return (
        a[0] >= b[0]
        and a[1] >= b[1]
        and a[0] + a[2] <= b[0] + b[2]
        and a[1] + a[3] <= b[1] + b[3]
    )


def locate(box, source, target):
    """Find this element of `source` inside `target`. Returns vertical shift or None."""
    x, y, w, h = box
    x0, y0 = max(0, x - PAD), max(0, y - PAD)
    crop = source[y0 : y + h + PAD, x0 : x + w + PAD]
    ch, cw = crop.shape[:2]
    # Search a narrow column (small sideways movement) over the full height.
    left = max(0, x0 - 40)
    strip = target[:, left : x0 + cw + 40]
    if strip.shape[0] < ch or strip.shape[1] < cw:
        return None
    scores = cv2.matchTemplate(strip, crop, cv2.TM_SQDIFF)
    # Check the best few positions; prefer the smallest movement among good ones.
    best = None
    for index in np.argsort(scores, axis=None)[:5]:
        ty, tx = np.unravel_index(index, scores.shape)
        diff = cv2.absdiff(strip[ty : ty + ch, tx : tx + cw], crop).max(axis=2)
        if np.mean(diff > PIXEL_THRESHOLD) <= MATCH_TOLERANCE:
            shift = int(ty) - y0
            if best is None or abs(shift) < abs(best):
                best = shift
    return best


def union(a, b):
    x, y = min(a[0], b[0]), min(a[1], b[1])
    return (x, y, max(a[0] + a[2], b[0] + b[2]) - x, max(a[1] + a[3], b[1] + b[3]) - y)


def near(a, b, gap):
    return (
        a[0] <= b[0] + b[2] + gap
        and b[0] <= a[0] + a[2] + gap
        and a[1] <= b[1] + b[3] + gap
        and b[1] <= a[1] + a[3] + gap
    )


def merge_boxes(boxes, gap=12):
    boxes = list(boxes)
    i = 0
    while i < len(boxes):
        for j in range(i + 1, len(boxes)):
            if near(boxes[i], boxes[j], gap):
                boxes[i] = union(boxes[i], boxes.pop(j))
                i = -1
                break
        i += 1
    return boxes


def compare_images(reference, actual, threshold=0.0, ignore=None):
    """Report only real changes; content that merely moved up/down is ignored."""
    if reference is None or actual is None:
        raise ValueError("Images are required")
    if reference.shape[1] != actual.shape[1]:
        return {"status": "SIZE_MISMATCH"}
    ignore = ignore or []

    ref_boxes = find_elements(reference, ignore)
    act_boxes = find_elements(actual, ignore)

    # Which elements exist unchanged in the other screenshot?
    anchors, ref_left = [], []  # anchors: (ref_y, act_y)
    for b in ref_boxes:
        shift = locate(b, reference, actual)
        if shift is None:
            ref_left.append(b)
        else:
            anchors.append((b[1], b[1] + shift))
    act_left = [b for b in act_boxes if locate(b, actual, reference) is None]

    def to_actual(box):
        """Predict where a reference box should now be, from nearby unchanged items."""
        x, y, w, h = box
        if not anchors:
            return box
        nearest = sorted(anchors, key=lambda a: abs(a[0] - y))[:5]
        shift = int(np.median([act - ref for ref, act in nearest]))
        return (x, max(0, y + shift), w, h)

    ref_left = merge_boxes(ref_left)
    act_left = merge_boxes(act_left)

    # A new bar at the top: everything above the first unchanged element.
    changes = []
    if anchors:
        first_ref, first_act = min(anchors, key=lambda a: a[1])
        if first_act - first_ref > 15:
            top = first_act - first_ref
            banner = [b for b in act_left if b[1] + b[3] / 2 < top]
            if banner:
                changes.append({"type": "NEW_BAR", "box": (0, 0, actual.shape[1], top)})
                act_left = [b for b in act_left if b not in banner]

    # Pair old and new elements found at the same place -> CHANGED.
    for old in ref_left:
        expected = to_actual(old)
        if expected[1] + expected[3] / 2 >= actual.shape[0]:
            continue  # only pushed below the visible screen, not removed
        partners = [b for b in act_left if near(b, expected, 8)]
        if partners:
            new = partners[0]
            for p in partners[1:]:
                new = union(new, p)
            act_left = [b for b in act_left if b not in partners]
            changes.append({"type": "CHANGED", "box": new})
        else:
            changes.append({"type": "REMOVED", "box": expected})
    for new in act_left:
        changes.append({"type": "ADDED", "box": new})

    changes.sort(key=lambda c: (c["box"][1], c["box"][0]))
    mask = np.zeros(actual.shape[:2], np.uint8)
    for c in changes:
        x, y, w, h = c["box"]
        mask[y : y + h, x : x + w] = 255

    diff_percent = float(np.count_nonzero(mask)) / mask.size * 100
    total = max(1, len(ref_boxes))
    return {
        "status": "PASS" if not changes or diff_percent < threshold else "FAIL",
        "similarity": round(100 * len(anchors) / total, 2),
        "diff_percent": round(diff_percent, 4),
        "mask": mask,
        "change_boxes": [c["box"] for c in changes],
        "changes": changes,
    }


def save_annotated_image(actual, mask, output_path, change_boxes=None):
    """Draw red rectangles around changed regions."""
    if actual is None or mask is None:
        raise ValueError("Image and mask are required")
    if mask.shape[:2] != actual.shape[:2]:
        raise ValueError("Image and mask dimensions do not match")
    result = actual.copy()
    for x, y, w, h in change_boxes or []:
        cv2.rectangle(
            result, (x, y), (min(x + w, actual.shape[1] - 2), y + h), (0, 0, 255), 2
        )
    folder = os.path.dirname(output_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    if not cv2.imwrite(output_path, result):
        raise ValueError("Could not save image")
    return result
