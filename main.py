import os
import sys

from app.baseline import create_baseline, get_baseline_folder
from app.comparator import compare_images, load_image, save_annotated_image
from app.database import create_tables, save_run, save_step


def get_steps(folder):
    """Return {step_number: filename} for files named like 001-action.png."""
    return {
        int(name.split("-")[0]): name
        for name in os.listdir(folder)
        if name.lower().endswith((".png", ".jpg", ".jpeg"))
    }


def compare_step(reference_path, actual_path, output_path):
    """Compare two screenshots, save the marked image and return the result."""
    reference = load_image(reference_path)
    actual = load_image(actual_path)
    result = compare_images(reference, actual)

    if result["status"] == "SIZE_MISMATCH":
        return {"status": "SIZE_MISMATCH"}

    save_annotated_image(actual, result["mask"], output_path, result["change_boxes"])

    for c in result["changes"]:
        print(f"   {c['type']} at {c['box']}")

    return {
        "status": result["status"],
        "similarity": result["similarity"],
        "diff_percent": result["diff_percent"],
        "threshold": 0.0,
        "reference_path": reference_path,
        "actual_path": actual_path,
        "annotated_path": output_path,
    }


def run_comparison(test_case, browser, viewport, run_id, folder):
    create_tables()
    baseline = get_baseline_folder(test_case, browser, viewport)
    actual = get_steps(folder)

    if not actual:
        print("No screenshots found!")
        return

    # First run: save these screenshots as the baseline.
    if not os.path.exists(baseline):
        create_baseline(folder, baseline)
        for number, name in sorted(actual.items()):
            save_step(
                run_id,
                {
                    "step_number": number,
                    "action": name.split("-", 1)[1],
                    "status": "BASELINE_CREATED",
                },
            )
        save_run(run_id, test_case, browser, viewport, "BASELINE_CREATED")
        print("Baseline created!")
        return

    reference = get_steps(baseline)
    overall = "PASS"

    for number in sorted(set(actual) | set(reference)):
        new, old = actual.get(number), reference.get(number)
        step = {"step_number": number, "action": new or old}

        try:
            if new is None:
                step["status"] = "MISSING_STEP"
            elif old is None:
                step["status"] = "NEW_STEP"
            elif new.split("-", 1)[1] != old.split("-", 1)[1]:
                step["status"] = "FAIL"  # a different action at this step
            else:
                step.update(
                    compare_step(
                        os.path.join(baseline, old),
                        os.path.join(folder, new),
                        os.path.join("annotated", run_id, new),
                    )
                )
        except Exception as error:
            step["status"] = "ERROR"
            print("Error:", error)

        save_step(run_id, step)
        print(f"Step {number:03d} | {step['action']} | {step['status']}")

        if step["status"] != "PASS":
            overall = "FAIL"

    save_run(run_id, test_case, browser, viewport, overall)
    print("Comparison completed:", overall)


if __name__ == "__main__":
    if len(sys.argv) != 6:
        print(
            "Usage: python main.py test_case browser viewport run_id screenshot_folder"
        )
        sys.exit(1)
    run_comparison(*sys.argv[1:])
