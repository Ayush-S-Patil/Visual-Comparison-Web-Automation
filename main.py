import os
import sys

from app.baseline import create_baseline, get_baseline_folder
from app.comparator import compare_images, load_image, save_annotated_image
from app.database import create_tables, save_run, save_step


def run_comparison(test_case, browser, viewport, run_id, screenshot_folder):

    create_tables()

    baseline = get_baseline_folder(test_case, browser, viewport)

    # Get only image files from the screenshot folder.
    screenshots = sorted(
        [
            file
            for file in os.listdir(screenshot_folder)
            if file.lower().endswith((".png", ".jpg", ".jpeg"))
            and os.path.isfile(os.path.join(screenshot_folder, file))
        ]
    )

    if not screenshots:
        print("No screenshots found!")
        return

    # First run: create baseline.
    if not os.path.exists(baseline):
        create_baseline(screenshot_folder, baseline)

        for file in screenshots:  # 001-login_page.png
            step_number = int(file.split("-")[0])  # Step Number 001 so 1
            action = file.split("-", 1)[1]

            save_step(
                run_id,
                {
                    "step_number": step_number,
                    "action": action,
                    "status": "BASELINE_CREATED",
                },
            )

        save_run(run_id, test_case, browser, viewport, "BASELINE_CREATED")

        print("Baseline created!")
        return

    reference_files = sorted(
        [
            file
            for file in os.listdir(baseline)
            if file.lower().endswith((".png", ".jpg", ".jpeg"))
            and os.path.isfile(os.path.join(baseline, file))
        ]
    )

    # Match screenshots using their step numbers.
    actual_steps = {int(file.split("-")[0]): file for file in screenshots}

    reference_steps = {int(file.split("-")[0]): file for file in reference_files}

    all_steps = sorted(set(actual_steps) | set(reference_steps))

    overall_status = "PASS"

    for i in all_steps:
        actual_file = actual_steps.get(i)
        reference_file = reference_steps.get(i)

        # Store the result of the current step.
        step_data = {
            "step_number": i,
            "action": actual_file or reference_file,
            "status": "PASS",
        }

        if actual_file is None:
            step_data["status"] = "MISSING_STEP"

        elif reference_file is None:
            step_data["status"] = "NEW_STEP"

        elif actual_file.split("-", 1)[1] != reference_file.split("-", 1)[1]:
            step_data["status"] = "FAIL"

        else:
            actual_path = os.path.join(screenshot_folder, actual_file)
            reference_path = os.path.join(baseline, reference_file)
            output_path = os.path.join("annotated", run_id, actual_file)

            try:
                reference = load_image(reference_path)
                actual = load_image(actual_path)

                result = compare_images(reference, actual)

                step_data.update(
                    {
                        "status": result["status"],
                        "similarity": result.get("similarity"),
                        "diff_percent": result.get("diff_percent"),
                        "threshold": 0.5,
                        "reference_path": reference_path,
                        "actual_path": actual_path,
                        "annotated_path": output_path,
                    }
                )

                if "mask" in result:
                    save_annotated_image(actual, result["mask"], output_path)

            except Exception as error:
                step_data["status"] = "ERROR"
                print("Error:", actual_file, error)

        # Save each step only once.
        save_step(run_id, step_data)

        print(f"Step {i:03d} | {step_data['action']} | {step_data['status']}")

        if step_data["status"] != "PASS":
            overall_status = "FAIL"

    save_run(run_id, test_case, browser, viewport, overall_status)

    print("Comparison completed:", overall_status)


if __name__ == "__main__":
    if len(sys.argv) != 6:
        print(
            "Usage: python main.py test_case browser viewport run_id screenshot_folder"
        )
        sys.exit(1)

    run_comparison(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
