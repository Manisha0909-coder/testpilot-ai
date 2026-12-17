
def evaluate_against_gold_labels(
    requirement_id: str,
    coverage_result: dict,
    gold_labels: dict,
) -> dict:
    """Compare predicted criterion-test-case pairs with human labels."""

    expected_pairs = set()
    predicted_pairs = set()

    requirement_labels = gold_labels[requirement_id]

    for criterion_id, test_case_ids in requirement_labels.items():
        for test_case_id in test_case_ids:
            expected_pairs.add((criterion_id, test_case_id))

    for criterion in coverage_result["criteria_results"]:
        criterion_id = criterion["criterion_id"]

        for test_case_id in criterion["covered_by"]:
            predicted_pairs.add((criterion_id, test_case_id))

    true_positives = expected_pairs & predicted_pairs
    false_positives = predicted_pairs - expected_pairs
    false_negatives = expected_pairs - predicted_pairs

    tp = len(true_positives)
    fp = len(false_positives)
    fn = len(false_negatives)

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return {
        "requirement_id": requirement_id,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "f1_score": round(f1_score * 100, 2),
        "false_positive_pairs": sorted(false_positives),
        "false_negative_pairs": sorted(false_negatives),
    }
