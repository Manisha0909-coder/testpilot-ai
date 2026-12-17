
from app.schemas.test_case import TestCase
from app.services.coverage_evaluator import normalize_text


def calculate_similarity(first_text: str, second_text: str) -> float:
    """Calculate Jaccard similarity between two text values."""
    first_keywords = normalize_text(first_text)
    second_keywords = normalize_text(second_text)

    union = first_keywords | second_keywords
    intersection = first_keywords & second_keywords

    return len(intersection) / len(union) if union else 0


def detect_duplicate_test_cases(test_cases: list[TestCase]) -> dict:
    duplicates = []
    compared_pairs = 0

    for i in range(len(test_cases)):
        for j in range(i + 1, len(test_cases)):
            first = test_cases[i]
            second = test_cases[j]

            if first.requirement_id != second.requirement_id:
                continue

            compared_pairs += 1

            first_text = " ".join([
                first.title,
                first.scenario,
                first.expected_result,
            ])

            second_text = " ".join([
                second.title,
                second.scenario,
                second.expected_result,
            ])

            similarity = calculate_similarity(first_text, second_text)

            first_empty_fields = {
                key for key, value in first.test_data.items()
                if not value.strip()
            }

            second_empty_fields = {
                key for key, value in second.test_data.items()
                if not value.strip()
            }

            same_empty_fields = first_empty_fields == second_empty_fields

            if similarity >= 0.65 and same_empty_fields:
                duplicates.append({
                    "test_case_id_1": first.test_case_id,
                    "test_case_id_2": second.test_case_id,
                    "similarity_score": round(similarity, 2),
                })

    return {
        "total_test_cases": len(test_cases),
        "compared_pairs": compared_pairs,
        "duplicate_pairs": len(duplicates),
        "duplicates": duplicates,
        "duplicate_rate": (
            round(len(duplicates) / compared_pairs * 100, 2)
            if compared_pairs else 0
        ),
    }
