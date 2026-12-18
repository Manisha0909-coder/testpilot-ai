import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase
from app.services.coverage_evaluator import evaluate_requirement_coverage


REPORT_PATH = "outputs/generalization_evaluation_report.json"

with open(REPORT_PATH, encoding="utf-8") as file:
    report = json.load(file)

record = next(
    item for item in report
    if item.get("requirement_id") == "REQ-SEARCH-001"
)

saved_result = record["result"]

requirement_data = {
    **saved_result["requirement_analysis"],
    "title": "Product Search",
    "description": (
        "Users should be able to search for products using keywords "
        "and view relevant search results."
    ),
    "priority": "high",
    "acceptance_criteria": [
        "System should display relevant products matching the search keyword.",
        "System should display a helpful message when no products match the search keyword.",
        "System should allow users to filter search results by product category.",
        "System should handle empty search input by displaying a validation message.",
    ],
}

requirement = Requirement(**requirement_data)

test_cases = [
    TestCase(**case)
    for case in saved_result["generated_test_cases"]
]

coverage = evaluate_requirement_coverage(requirement, test_cases)

print("\nPRODUCT SEARCH — UPDATED COVERAGE")
print(json.dumps(coverage, indent=2))
output_path = "outputs/product_search_coverage_re_evaluated.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(coverage, file, indent=2)

print(f"\nUpdated coverage report saved to: {output_path}")
print("\nSaved report was not modified.")
