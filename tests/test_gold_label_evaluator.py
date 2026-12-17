
from app.services.gold_label_evaluator import (
    evaluate_against_gold_labels,
)


def test_gold_label_evaluator_calculates_metrics():
    requirement_id = "REQ-LOGIN-001"

    gold_labels = {
        "REQ-LOGIN-001": {
            "AC-001": ["TC-001", "TC-007", "TC-008", "TC-009"],
            "AC-002": ["TC-002", "TC-003"],
            "AC-003": ["TC-004", "TC-005"],
            "AC-004": ["TC-006"],
        }
    }

    coverage_result = {
        "criteria_results": [
            {
                "criterion_id": "AC-001",
                "covered_by": ["TC-001", "TC-007"],
            },
            {
                "criterion_id": "AC-002",
                "covered_by": ["TC-002", "TC-003"],
            },
            {
                "criterion_id": "AC-003",
                "covered_by": [
                    "TC-001", "TC-002", "TC-003", "TC-004",
                    "TC-005", "TC-006", "TC-007", "TC-008",
                    "TC-009", "TC-010",
                ],
            },
            {
                "criterion_id": "AC-004",
                "covered_by": [
                    "TC-001", "TC-002", "TC-003", "TC-004",
                    "TC-005", "TC-006", "TC-007", "TC-008",
                    "TC-009", "TC-010",
                ],
            },
        ]
    }

    result = evaluate_against_gold_labels(
        requirement_id,
        coverage_result,
        gold_labels,
    )

    assert result["true_positives"] == 7
    assert result["false_positives"] == 17
    assert result["false_negatives"] == 2

    assert result["precision"] == 29.17
    assert result["recall"] == 77.78
    assert result["f1_score"] == 42.42


def test_perfect_predictions_return_100_percent():
    result = evaluate_against_gold_labels(
        "REQ-LOGIN-001",
        {
            "criteria_results": [
                {
                    "criterion_id": "AC-001",
                    "covered_by": ["TC-001", "TC-007"],
                }
            ]
        },
        {
            "REQ-LOGIN-001": {
                "AC-001": ["TC-001", "TC-007"]
            }
        },
    )

    assert result["precision"] == 100.0
    assert result["recall"] == 100.0
    assert result["f1_score"] == 100.0


def test_no_predictions_return_zero_metrics():
    result = evaluate_against_gold_labels(
        "REQ-LOGIN-001",
        {"criteria_results": []},
        {
            "REQ-LOGIN-001": {
                "AC-001": ["TC-001"]
            }
        },
    )

    assert result["precision"] == 0
    assert result["recall"] == 0
    assert result["f1_score"] == 0


def test_no_expected_mappings_return_zero_metrics():
    result = evaluate_against_gold_labels(
        "REQ-LOGIN-001",
        {"criteria_results": []},
        {"REQ-LOGIN-001": {}},
    )

    assert result["precision"] == 0
    assert result["recall"] == 0
    assert result["f1_score"] == 0
