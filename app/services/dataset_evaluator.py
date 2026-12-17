import json
from pathlib import Path


def load_evaluation_result(file_path: Path) -> dict:
    """Load a successful requirement evaluation."""

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not data or data[0].get("status") != "success":
        raise ValueError(
            f"Evaluation failed or is empty: {file_path}"
        )

    return data[0]["result"]["evaluation_report"]


def evaluate_dataset_results() -> dict:
    """Combine individual requirement evaluation reports."""

    project_root = Path(__file__).resolve().parents[2]
    output_dir = project_root / "outputs"

    evaluation_files = [
        "login_baseline.json",
        "registration_baseline.json",
        "password_reset_improved.json",
    ]

    reports = [
        load_evaluation_result(output_dir / filename)
        for filename in evaluation_files
    ]

    total_test_cases = sum(
        report["summary"]["total_test_cases"]
        for report in reports
    )

    total_criteria = sum(
        report["coverage"]["total_acceptance_criteria"]
        for report in reports
    )

    covered_criteria = sum(
        report["coverage"]["covered_criteria"]
        for report in reports
    )

    average_completeness = (
        sum(
            report["summary"]["average_completeness"]
            * report["summary"]["total_test_cases"]
            for report in reports
        ) / total_test_cases
        if total_test_cases else 0
    )

    total_compared_pairs = sum(
        report["duplicates"]["compared_pairs"]
        for report in reports
    )

    total_duplicate_pairs = sum(
        report["duplicates"]["duplicate_pairs"]
        for report in reports
    )

    return {
        "total_requirements": len(reports),
        "total_test_cases": total_test_cases,
        "requirement_coverage": round(
            covered_criteria / total_criteria * 100, 2
        ) if total_criteria else 0,
        "average_completeness": round(
            average_completeness, 2
        ),
        "duplicate_rate": round(
            total_duplicate_pairs / total_compared_pairs * 100, 2
        ) if total_compared_pairs else 0,
        "individual_reports": [
            report["summary"] for report in reports
        ],
    }


def save_consolidated_report(report: dict) -> Path:
    """Save the consolidated dataset evaluation report."""

    project_root = Path(__file__).resolve().parents[2]
    output_dir = project_root / "outputs"

    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = output_dir / "consolidated_evaluation_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return report_path


def run_dataset_evaluation() -> dict:
    """Calculate and save the consolidated dataset evaluation."""

    report = evaluate_dataset_results()

    report_path = save_consolidated_report(report)

    print(f"Consolidated report saved to: {report_path}")

    return report
