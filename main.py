import os
import json
import argparse
from datetime import datetime

from config import load_config

from checks import (
    DiskSpaceCheck,
    FolderSizeCheck,
    LargeFileCheck,
    FileAgeCheck
)


# Enable ANSI colours on Windows
os.system('')


# Colours
COLORS = {
    "OK": "\033[92m",
    "WARN": "\033[93m",
    "FAIL": "\033[91m",
    "RESET": "\033[0m"
}


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(BASE_DIR, "history.json")


# Load History
def load_history():

    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []


# Save History
def save_history(results):

    history = load_history()

    history.append({
        "timestamp": datetime.now().isoformat(),
        "results": results
    })

    # Keep only last 50 runs
    history = history[-50:]

    with open(HISTORY_FILE, "w") as file:
        json.dump(history, file, indent=2)


# Create Check Objects
def create_checks(config):

    checks = []

    # Disk Space
    checks.append(
        DiskSpaceCheck(
            config["min_free_percent"],
            config["critical_free_percent"]
        )
    )

    # Folder Size and Large File
    for folder in config["folders_to_watch"]:

        path = os.path.expanduser(folder)

        checks.append(
            FolderSizeCheck(
                path,
                config["max_folder_mb"]
            )
        )

        checks.append(
            LargeFileCheck(
                path,
                config["large_file_mb"],
                config["max_large_files"]
            )
        )

    # Optional File Age Check
    if config.get("backup_folder"):

        backup_path = os.path.expanduser(
            config["backup_folder"]
        )

        checks.append(
            FileAgeCheck(backup_path, days=7)
        )

    return checks


# Display Results
def display_results(results):

    print("\n========== SYSTEM HEALTH REPORT ==========\n")

    for result in results:

        status = result["status"]

        color = COLORS[status]

        print(
            f"{color}[{status}]{COLORS['RESET']} "
            f"{result['name']} - {result['detail']}"
        )

    print("\n==========================================\n")


# Failure Summary
def show_summary():

    history = load_history()

    if not history:
        print("No monitoring history available.")
        return

    failure_count = {}

    for run in history:

        for result in run["results"]:

            name = result["name"]

            if name not in failure_count:
                failure_count[name] = 0

            if result["status"] == "FAIL":
                failure_count[name] += 1

    print("\n========== FAILURE SUMMARY ==========\n")

    for name, count in failure_count.items():

        print(f"{name}: {count} failures")

    print(f"\nTotal runs: {len(history)}")


# Main Program
def main():

    parser = argparse.ArgumentParser(
        description="System Health Monitoring Tool"
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show previous failure summary"
    )

    args = parser.parse_args()

    # Summary option
    if args.summary:
        show_summary()
        return

    # Load configuration
    config = load_config()

    # Create checks
    checks = create_checks(config)

    results = []

    # Run every check
    for check in checks:

        result = check.run()

        results.append(result)

    # Display results
    display_results(results)

    # Save results
    save_history(results)


if __name__ == "__main__":
    main()
