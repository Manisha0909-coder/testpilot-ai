
from app.schemas.test_case import TestCase


def evaluate_test_case_completeness(
    test_cases: list[TestCase],
) -> dict:
    """
    Evaluate the completeness of generated test cases.

    Checks:
    - Meaningful title
    - Scenario description
    - Preconditions field
    - Execution steps
    - Test data field
    - Expected result
    """

    results = []

    for case in test_cases:
        checks = {
            "title": bool(case.title.strip()),
            "scenario": bool(case.scenario.strip()),
            "preconditions": isinstance(case.preconditions, list),
            "steps": bool(case.steps) and all(
                step.strip() for step in case.steps
            ),
            "test_data": isinstance(case.test_data, dict),
            "expected_result": bool(case.expected_result.strip()),
        }

        passed_checks = sum(checks.values())
        total_checks = len(checks)

        completeness_score = (
            passed_checks / total_checks * 100
        )

        results.append({
            "test_case_id": case.test_case_id,
            "completeness_score": round(completeness_score, 2),
            "passed_checks": passed_checks,
            "total_checks": total_checks,
            "is_complete": passed_checks == total_checks,
            "checks": checks,
        })

    total_cases = len(results)

    average_score = (
        sum(item["completeness_score"] for item in results)
        / total_cases
        if total_cases else 0
    )

    return {
        "total_test_cases": total_cases,
        "average_completeness_score": round(average_score, 2),
        "complete_test_cases": sum(
            item["is_complete"] for item in results
        ),
        "incomplete_test_cases": sum(
            not item["is_complete"] for item in results
        ),
        "test_case_results": results,
    }
