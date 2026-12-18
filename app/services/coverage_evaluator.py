
import re

from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "should", "must", "be", "to", "with", "and",
    "or", "of", "for", "in", "on", "by", "user",
    "system", "able", "using", "set", "requests", "request",
    "addresses", "address", "link", "links", "do", "does",
    "not", "that", "allow",
}


SYNONYMS = {
    # Successful login
    "successfully": "success",
    "successful": "success",
    "redirected": "success",
    "established": "success",
    "dashboard": "success",
    "session": "success",

    # Login terminology
    "logged": "login",
    "logging": "login",
    "logs": "login",

    # Invalid credentials
    "reject": "invalid",
    "rejected": "invalid",
    "rejection": "invalid",

    # Required fields
    "required": "missing",
    "credentials": "credential",
    "fields": "field",

    "passwords": "password",
    "requirements": "requirement",
    "error": "invalid",
}


def normalize_text(text: str) -> set[str]:
    """Convert text into normalized keywords."""

    words = re.findall(r"[a-zA-Z]+", text.lower())
    normalized_words = set()

    for word in words:
        # Normalize common plural forms.
        if len(word) > 4 and word.endswith("ies"):
            word = word[:-3] + "y"

        elif (
            len(word) > 3
            and word.endswith("s")
            and not word.endswith(("ss", "us", "is"))
        ):
            word = word[:-1]

        # Normalize common verb forms.
        if len(word) > 5 and word.endswith("ing"):
            word = word[:-3]

        elif len(word) > 4 and word.endswith("ed"):
            word = word[:-2]

        if word in STOP_WORDS:
            continue

        word = SYNONYMS.get(word, word)
        normalized_words.add(word)

    return normalized_words


def classify_criterion(criterion: str) -> str:
    """Classify an acceptance criterion by expected behavior."""

    keywords = normalize_text(criterion)

    negative_keywords = {
        "reject", "rejected", "rejection",
        "invalid", "incorrect", "fail", "fails",
        "failure", "denied", "deny",
    }

    positive_keywords = {
        "successfully", "success", "successful",
        "valid", "allow", "allowed",
    }

    required_keywords = {
        "required", "missing", "mandatory",
        "empty", "blank",
    }

    lockout_keywords = {
        "locked", "lockout", "temporarily",
        "repeated", "attempts",
    }

    if keywords & lockout_keywords:
        return "lockout"

    if keywords & required_keywords:
        return "required"

    if keywords & negative_keywords:
        return "negative"

    if keywords & positive_keywords:
        return "positive"

    return "unspecified"


CRITERION_SIGNALS = {
    "duplicate_email": {
        "duplicate", "already", "registered",
    },
    "required_fields": {
        "required", "missing", "empty", "blank",
    },
    "minimum_password": {
        "minimum", "min", "length", "short",
    },
    "registration": {
        "register", "registration", "account",
    },
}


def matches_specific_behavior(
    criterion: str,
    case_text: str,
) -> bool | None:
    """Check specific semantic conditions for criterion matching."""

    criterion_lower = criterion.lower()
    case_lower = case_text.lower()

        # Product Search: display relevant matching products
    if (
        "relevant products" in criterion_lower
        and "search keyword" in criterion_lower
    ):
        return (
            "matching products" in case_lower
            or "relevant products" in case_lower
        ) and not any(
            phrase in case_lower
            for phrase in [
                "no matching products",
                "no products match",
                "no products found",
                "no results",
                "no matching results",
            ]
        )

    # Login: reject invalid credentials
    if (
        "invalid credentials" in criterion_lower
        or "reject invalid credentials" in criterion_lower
    ):
        return (
            any(
                keyword in case_lower
                for keyword in [
                    "incorrect password",
                    "incorrect email",
                    "invalid password",
                    "invalid email",
                    "email is not registered",
                    "not registered",
                ]
            )
            and not any(
                keyword in case_lower
                for keyword in [
                    "empty",
                    "blank",
                    "required",
                    "lockout",
                    "locked",
                ]
            )
        )

    # Password reset: send link to registered email
    if (
        "password reset" in criterion_lower
        and "registered email" in criterion_lower
        and "send" in criterion_lower
    ):
        return (
            "system sends" in case_lower
            and "password reset link" in case_lower
            and "registered email" in case_lower
            and "reject" not in case_lower
        )

    # Password reset: reject unregistered email
    if (
        "password reset" in criterion_lower
        and "unregistered email" in criterion_lower
    ):
        return (
            "unregistered" in case_lower
            and (
                "reject" in case_lower
                or "not registered" in case_lower
            )
        )

    # Password reset: set new password using valid reset link
    if (
        "valid reset link" in criterion_lower
        and "new password" in criterion_lower
    ):
        return (
            "valid password reset link" in case_lower
            and (
                "sets a new password" in case_lower
                or "set a new password" in case_lower
            )
        )

    # Password reset: reject expired or invalid reset links
    if (
        "expired" in criterion_lower
        and "invalid" in criterion_lower
        and "reset link" in criterion_lower
    ):
        return (
            (
                "expired" in case_lower
                and "reset link" in case_lower
            )
            or (
                "tampered" in case_lower
                and "reset link" in case_lower
            )
            or "invalid reset link" in case_lower
            or "link is invalid" in case_lower
        )

    # Duplicate email registration
    if (
        "duplicate" in criterion_lower
        or "already registered" in criterion_lower
    ):
        return (
            "email" in case_lower
            and (
                "duplicate" in case_lower
                or "already registered" in case_lower
            )
        )

    # Required email or password fields
    if "required" in criterion_lower and (
        "email" in criterion_lower or "password" in criterion_lower
    ):
        missing_field_pattern = (
            r"(missing|empty|blank|without|no)\s+"
            r"(?:providing\s+)?(?:the\s+)?(email|password)"
            r"|"
            r"(email|password)\s+(?:field\s+)?(?:is\s+)?"
            r"(missing|required|empty|blank)"
        )

        return bool(re.search(missing_field_pattern, case_lower))

    # Minimum password requirements
    if "minimum" in criterion_lower and "password" in criterion_lower:
        return (
            "password" in case_lower
            and any(
                word in case_lower
                for word in ["minimum", "short", "length"]
            )
            and (
                "below" in case_lower
                or "short" in case_lower
                or "does not meet" in case_lower
                or "not meet" in case_lower
            )
        )

    # Product Search: display a helpful message when no products match
    if (
        "helpful message" in criterion_lower
        and "no products match" in criterion_lower
    ):
        return (
            "helpful message" in case_lower
            and (
                "no products match" in case_lower
                or "no matching products" in case_lower
            )
            and not (
                re.search(r"\beither\b", case_lower)
                or re.search(r"\bor\b", case_lower)
            )
        )
    return None


    
def evaluate_requirement_coverage(
    requirement: Requirement,
    test_cases: list[TestCase],
) -> dict:
    """
    Evaluate how well generated test cases cover
    the requirement's acceptance criteria.

    Uses deterministic keyword matching.
    """

    matching_cases = [
        case for case in test_cases
        if case.requirement_id == requirement.requirement_id
    ]

    results = []

    for index, criterion in enumerate(
        requirement.acceptance_criteria, start=1
    ):
        criterion_keywords = normalize_text(criterion)
        criterion_type = classify_criterion(criterion)

        covered_by = []
        matched_keywords = set()

        for case in matching_cases:
            case_text = " ".join([
                case.title,
                case.scenario,
                case.expected_result,
                *case.steps,
            ])

            case_keywords = normalize_text(case_text)
            case_text_lower = case_text.lower()

            if criterion_type == "unspecified":
                behavior_matches = True

            elif criterion_type in {"positive", "negative"}:
                is_lockout_case = any(
                    keyword in case_text_lower
                    for keyword in [
                        "lockout",
                        "locked",
                        "lock",
                        "repeated failed",
                        "multiple failed",
                    ]
                )

                behavior_matches = (
                    case.test_type.value == criterion_type
                    and not (
                        criterion_type == "negative"
                        and is_lockout_case
                    )
                )

            elif criterion_type == "required":
                behavior_matches = any(
                    keyword in case_text_lower
                    for keyword in [
                        "required",
                        "empty",
                        "blank",
                        "missing",
                    ]
                )

            elif criterion_type == "lockout":
                behavior_matches = any(
                    keyword in case_text_lower
                    for keyword in [
                        "lockout",
                        "locked",
                        "lock",
                        "repeated failed",
                        "multiple failed",
                    ]
                )

            else:
                behavior_matches = False

            if not behavior_matches:
                continue

            specific_match = matches_specific_behavior(
                criterion,
                case_text,
            )

            if specific_match is False:
                continue

            current_matches = criterion_keywords & case_keywords

            case_coverage_score = (
                len(current_matches) / len(criterion_keywords)
                if criterion_keywords else 0
            )

            # Link only test cases that individually meet the threshold.
            if specific_match is True or case_coverage_score >= 0.75:
                covered_by.append(case.test_case_id)
                matched_keywords.update(
                    criterion_keywords if specific_match is True
                    else current_matches
                )

        coverage_score = (
            len(matched_keywords) / len(criterion_keywords)
            if criterion_keywords else 0
        )

        is_covered = coverage_score >= 0.75

        results.append({
            "criterion_id": f"AC-{index:03d}",
            "criterion": criterion,
            "coverage_score": round(coverage_score, 2),
            "covered": is_covered,
            "covered_by": covered_by,
            "missing_keywords": sorted(
                criterion_keywords - matched_keywords
            ),
        })

    total_criteria = len(results)

    covered_criteria = sum(
        result["covered"] for result in results
    )

    overall_coverage = (
        covered_criteria / total_criteria * 100
        if total_criteria else 0
    )

    return {
        "requirement_id": requirement.requirement_id,
        "total_acceptance_criteria": total_criteria,
        "covered_criteria": covered_criteria,
        "uncovered_criteria": total_criteria - covered_criteria,
        "coverage_percentage": round(overall_coverage, 2),
        "criteria_results": results,
    }


