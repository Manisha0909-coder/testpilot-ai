
import json
from pathlib import Path

from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase

from app.services.coverage_evaluator import (
    evaluate_requirement_coverage,
)

from app.services.completeness_evaluator import (
    evaluate_test_case_completeness,
)

from app.services.duplicate_detector import (
    detect_duplicate_test_cases,
)

from app.services.gold_label_evaluator import (
    evaluate_against_gold_labels,
)


def generate_evaluation_report(
    requirement: Requirement,
    test_cases: list[TestCase],
) -> dict:
    """Generate a combined quality evaluation report."""

    # 1. Evaluate requirement coverage.
    coverage_report = evaluate_requirement_coverage(
        requirement,
        test_cases,
    )

    # 2. Evaluate test case completeness.
    completeness_report = evaluate_test_case_completeness(
        test_cases,
    )

    # 3. Detect duplicate test cases.
    duplicate_report = detect_duplicate_test_cases(
        test_cases,
    )

    # 4. Evaluate against human-verified gold labels.
    gold_labels_path = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "evaluation"
        / "gold_labels.json"
    )

    gold_label_report = None

    if gold_labels_path.exists():
        with gold_labels_path.open(encoding="utf-8") as file:
            gold_labels = json.load(file)

        if requirement.requirement_id in gold_labels:
            gold_label_report = evaluate_against_gold_labels(
                requirement.requirement_id,
                coverage_report,
                gold_labels,
            )

    # 5. Combine all evaluation results.
    return {
        "requirement_id": requirement.requirement_id,
        "summary": {
            "total_test_cases": len(test_cases),
            "requirement_coverage": coverage_report[
                "coverage_percentage"
            ],
            "average_completeness": completeness_report[
                "average_completeness_score"
            ],
            "duplicate_rate": duplicate_report[
                "duplicate_rate"
            ],
            "precision": (
                gold_label_report["precision"]
                if gold_label_report else None
            ),
            "recall": (
                gold_label_report["recall"]
                if gold_label_report else None
            ),
            "f1_score": (
                gold_label_report["f1_score"]
                if gold_label_report else None
            ),
        },
        "coverage": coverage_report,
        "completeness": completeness_report,
        "duplicates": duplicate_report,
        "gold_label_evaluation": gold_label_report,
    }
