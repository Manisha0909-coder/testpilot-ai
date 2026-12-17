
import re

from app.schemas.requirement import Requirement


def contains_keyword(text: str, keywords: list[str]) -> bool:
    """Check whether text contains any complete keyword."""
    return any(
        re.search(rf"\b{re.escape(keyword)}\b", text)
        for keyword in keywords
    )


def analyze_requirement(requirement: Requirement) -> dict:
    """
    Analyze a software requirement and its acceptance criteria
    using deterministic Python rules.
    """

    description = requirement.description.lower()

    # Combine description and acceptance criteria.
    all_text = " ".join(
        [requirement.description, *requirement.acceptance_criteria]
    ).lower()

    analysis = {
        "requirement_id": requirement.requirement_id,
        "title": requirement.title,
        "actions": [],
        "conditions": [],
        "expected_behaviors": [],
        "negative_behaviors": [],
        "acceptance_criteria_count": len(requirement.acceptance_criteria),
        "acceptance_criteria_analysis": [],
    }

    # Identify common user actions.
    action_keywords = [
        "login",
        "log in",
        "register",
        "signup",
        "sign up",
        "checkout",
        "search",
        "update",
        "delete",
        "create",
    ]

    for keyword in action_keywords:
        if re.search(rf"\b{re.escape(keyword)}\b", all_text):
            analysis["actions"].append(keyword)

    # Identify common conditions.
    condition_keywords = [
        "valid",
        "invalid",
        "registered",
        "unregistered",
        "empty",
        "required",
        "incorrect",
        "locked",
    ]

    for keyword in condition_keywords:
        if re.search(rf"\b{re.escape(keyword)}\b", all_text):
            analysis["conditions"].append(keyword)

    # Identify positive behavior.
    positive_keywords = [
        "successfully",
        "successful",
        "allow",
        "access",
        "valid",
    ]

    if contains_keyword(all_text, positive_keywords):
        analysis["expected_behaviors"].append(
            "The requested action should succeed under valid conditions."
        )

    # Identify negative behavior.
    negative_keywords = [
        "invalid",
        "incorrect",
        "empty",
        "error",
        "reject",
        "deny",
        "locked",
        "unregistered",
    ]

    if contains_keyword(all_text, negative_keywords):
        analysis["negative_behaviors"].append(
            "Invalid or restricted conditions should be handled appropriately."
        )

    # Analyze each acceptance criterion individually.
    for criterion in requirement.acceptance_criteria:
        criterion_text = criterion.lower()

        if contains_keyword(criterion_text, negative_keywords):
            category = "negative"

        elif contains_keyword(criterion_text, positive_keywords):
            category = "positive"

        else:
            category = "unspecified"

        analysis["acceptance_criteria_analysis"].append({
            "criterion": criterion,
            "category": category,
        })

    return analysis
