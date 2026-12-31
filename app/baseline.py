import os
import shutil


def get_baseline_folder(test_case, browser, viewport):
    folder = os.path.join("baselines", test_case, browser, viewport)

    return folder


def create_baseline(source_folder, baseline_folder):

    # Do not overwrite an existing baseline.
    if os.path.exists(baseline_folder):
        raise FileExistsError("Baseline already exists")

    os.makedirs(baseline_folder)

    # Copy screenshots into the baseline folder.
    for file in os.listdir(source_folder):
        source = os.path.join(source_folder, file)
        destination = os.path.join(baseline_folder, file)

        if os.path.isfile(source):
            shutil.copy2(
                source, destination
            )  # used copy2() to preserve the act ss and copy the copy ss


def find_baseline(baseline_folder):

    # Return the baseline folder if it exists.
    if os.path.exists(baseline_folder):
        return baseline_folder

    return None
