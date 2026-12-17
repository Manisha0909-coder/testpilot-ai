import json
import shutil
from pathlib import Path

from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase

from app.services.evaluation_report import (
    generate_evaluation_report,
)
from app.services.dataset_evaluator import (
    run_dataset_evaluation,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "outputs"
REQUIREMENTS_FILE = (
    PROJECT_ROOT / "data" / "evaluation" / "requirements.json"
)

EVALUATION_FILES = [
    "login_baseline.json",
    "registration_baseline.json",
    "password_reset_improved.json",
]

def load_requirements() -> dict[str, Requirement]:
    """Load original requirements and validate them."""

    with REQUIREMENTS_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:
        requirement_data = json.load(file)

    return {
        item["requirement_id"]: Requirement(**item)
        for item in requirement_data
    }

def load_test_cases(result: dict) -> list[TestCase]:
    """Load and validate previously generated test cases."""

    generated_cases = result.get("generated_test_cases", [])

    return [
        TestCase(**item)
        for item in generated_cases
    ]

def refresh_individual_reports(
    requirements: dict[str, Requirement],
) -> None:
    """Recalculate reports using the latest evaluation logic."""

    for filename in EVALUATION_FILES:
        file_path = OUTPUT_DIR / filename

        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not data or data[0].get("status") != "success":
            raise ValueError(
                f"Evaluation failed or is empty: {filename}"
            )

        result = data[0]["result"]
        requirement_id = result["requirement_id"]

        if requirement_id not in requirements:
            raise ValueError(
                f"Requirement not found: {requirement_id}"
            )

        requirement = requirements[requirement_id]
        test_cases = load_test_cases(result)

        evaluation_report = generate_evaluation_report(
            requirement,
            test_cases,
        )

        result["evaluation_report"] = evaluation_report

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        print(f"Refreshed: {filename}")

def main() -> None:
    """Refresh individual and consolidated evaluation reports."""

    requirements = load_requirements()

    refresh_individual_reports(requirements)

    print("\nGenerating consolidated evaluation report...")

    report = run_dataset_evaluation()

    print("\nDataset Evaluation Summary")
    print("--------------------------")
    print(f"Total requirements: {report['total_requirements']}")
    print(f"Total test cases: {report['total_test_cases']}")
    print(f"Requirement coverage: {report['requirement_coverage']}%")
    print(f"Average completeness: {report['average_completeness']}%")
    print(f"Duplicate rate: {report['duplicate_rate']}%")


if __name__ == "__main__":
    main()