
import json
import time

from app.services.logger import setup_logger

from pydantic import TypeAdapter, ValidationError

from app.config import get_settings
from app.schemas.requirement import Requirement
from app.schemas.test_case import TestCase
from app.services.llm_client import create_openrouter_client
from app.services.requirement_analyzer import analyze_requirement

logger = setup_logger()


def _validate_test_cases(generated_data: list, requirement: Requirement) -> list[TestCase]:
    """Validate generated test cases and return typed TestCase objects."""

    adapter = TypeAdapter(list[TestCase])

    try:
        test_cases = adapter.validate_python(generated_data)
    except ValidationError as error:
        raise ValueError(
            f"Generated test cases failed validation: {error}"
        ) from error

    test_case_ids = [case.test_case_id for case in test_cases]

    if len(test_case_ids) != len(set(test_case_ids)):
        raise ValueError("The LLM generated duplicate test case IDs.")

    for test_case in test_cases:
        if test_case.requirement_id != requirement.requirement_id:
            raise ValueError(
                "A generated test case has an incorrect requirement ID."
            )

    return test_cases

def generate_test_cases(requirement: Requirement) -> list[TestCase]:
    """
    Generate test cases from a software requirement using an LLM.

    Python handles requirement analysis and output validation.
    The LLM handles test-case generation.
    """

    # 1. Analyze the requirement using deterministic Python.
    analysis = analyze_requirement(requirement)

    # 2. Prepare the LLM prompt.
    prompt = f"""
You are an experienced software QA engineer.

Generate test cases for the following software requirement.

REQUIREMENT:
{requirement.model_dump_json(indent=2)}

REQUIREMENT ANALYSIS:
{json.dumps(analysis, indent=2)}

INSTRUCTIONS:
- Generate positive, negative, boundary and edge cases where applicable.
- Cover all acceptance criteria.
- Do not invent unsupported business rules.
- Every test case must be traceable to the requirement description
  or at least one acceptance criterion.
- Do not assume undocumented application behavior.
- Do not assume case sensitivity, whitespace trimming,
  Unicode support, performance limits, or input restrictions
  unless explicitly stated in the requirement.
- Do not write expected results that depend on unsupported
  business rules.
- Prefer meaningful scenarios that directly validate the
  stated acceptance criteria.
- Additional edge cases are allowed only when they do not
  introduce unsupported expected behavior.
- If a behavior is unspecified, do not present it as a
  confirmed system requirement.
- Use the exact requirement_id provided.
- Give every test case a unique test_case_id.
- Every test case MUST contain all fields shown in the JSON structure.
- The "scenario" field is mandatory for EVERY test case.
- Never omit, rename, or leave any required field empty.
- Before returning the JSON array, verify that every item contains:
  test_case_id, requirement_id, title, scenario, test_type,
  priority, preconditions, steps, test_data, expected_result,
  automation_candidate.
- Ensure every scenario contains at least 10 characters.
- Include clear execution steps and expected results.
- Return only a valid JSON array.
- Do not include Markdown code fences or explanations.
- Return strict JSON only, parseable by Python json.loads().
- Never generate Python expressions, variables, arithmetic, or string concatenation.
- All test_data values must be literal JSON strings.
- Do not use expressions such as "a" * 256.
- Do not use alternative expected outcomes such as "either...or".
- Every expected_result must describe one specific outcome.
- Do not invent unsupported business rules or validation limits.
- Do not include Markdown code fences.

IMPORTANT:
- Every value inside the test_data object must be a JSON string.
- Never use Boolean, numeric, null, array, or object values.
- For example, use "expired_link": "true", not "expired_link": true.

Each array item must follow this structure:
{{
    "test_case_id": "TC-001",
    "requirement_id": "{requirement.requirement_id}",
    "title": "Test case title",
    "scenario": "Scenario description",
    "test_type": "positive",
    "priority": "high",
    "preconditions": [],
    "steps": ["Step 1", "Step 2"],
    "test_data": {{}},
    "expected_result": "Expected behavior",
    "automation_candidate": true
}}
"""

    # 3. Send the prompt to the configured free model.
    settings = get_settings()
    client = create_openrouter_client()

    start_time = time.perf_counter()

    response = client.chat.send(
        model=settings.openrouter_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You generate accurate software test cases. "
                    "Follow the requested JSON structure."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0,
        max_tokens=3000,
        reasoning={"effort": "none"},
    )
    print("Finish reason:", response.choices[0].finish_reason)

    llm_latency = time.perf_counter() - start_time

    logger.info(
        "LLM request completed in %.2f seconds for requirement %s",
        llm_latency,
        requirement.requirement_id,
    )

    usage = response.usage

    if usage is not None:
        logger.info(
            "LLM token usage for requirement %s: "
            "prompt=%d, completion=%d, total=%d",
            requirement.requirement_id,
            usage.prompt_tokens,
            usage.completion_tokens,
            usage.total_tokens,
        )
    else:
        logger.warning(
            "LLM token usage unavailable for requirement %s",
            requirement.requirement_id,
        )

    
    # 4. Extract the generated content.
    content = response.choices[0].message.content
    print("Response length:", len(content) if content else 0)

    if not isinstance(content, str) or not content.strip():
        raise ValueError("The LLM returned an empty response.")

    # 5. Parse the JSON response.
    try:
        generated_data = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"The LLM returned invalid JSON at line {error.lineno}, "
            f"column {error.colno}: {error.msg}. "
            f"Response excerpt: {content[:500]}"
        ) from error

    if not isinstance(generated_data, list):
        raise ValueError(
            "Expected the LLM to return a JSON array of test cases."
        )


    # 6. Validate the generated test cases.
    try:
        return _validate_test_cases(generated_data, requirement)

    except ValueError as first_error:
        logger.warning(
            "Initial test-case validation failed for %s. Retrying once.",
            requirement.requirement_id,
        )

        # 7. Ask the LLM to correct the invalid response.
        retry_response = client.chat.send(
            model=settings.openrouter_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a software QA engineer. "
                        "Return only valid JSON test cases."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"The following test cases failed validation:\n"
                        f"{json.dumps(generated_data, indent=2)}\n\n"
                        f"Validation error:\n{first_error}\n\n"
                        "Correct the test cases. Preserve their intent. "
                        "Ensure every item contains all required fields, "
                        "especially scenario. Return only a valid JSON array."
                    ),
                },
            ],
            temperature=0,
            max_tokens=3000,
            reasoning={"effort": "none"},
        )

        retry_content = retry_response.choices[0].message.content

        if not isinstance(retry_content, str) or not retry_content.strip():
            raise ValueError("The LLM returned an empty retry response.")

        try:
            retry_data = json.loads(retry_content)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"The retry response contained invalid JSON: {error}"
            ) from error

        if not isinstance(retry_data, list):
            raise ValueError("The retry response must be a JSON array.")

        try:
            return _validate_test_cases(retry_data, requirement)
        except ValueError as retry_error:
            raise ValueError(
                f"Test-case generation failed after one retry: {retry_error}"
            ) from retry_error
