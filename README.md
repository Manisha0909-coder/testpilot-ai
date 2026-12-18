# TestPilot AI — AI-Powered Software Quality Engineering Platform

TestPilot AI is an AI-powered software quality engineering project that converts natural-language software requirements into structured test cases and evaluates the generated test cases using multiple evaluation techniques.

The project combines deterministic Python logic with Large Language Model (LLM) capabilities to automate parts of the software test design process.

**Current version:** V1 — Hybrid Python + LLM pipeline with CLI and FastAPI interfaces.

## Project Overview

Writing effective test cases from software requirements is an important but time-consuming activity in software quality engineering.

TestPilot AI explores how LLMs can assist this process by:

- Analyzing software requirements and acceptance criteria.
- Generating positive, negative, boundary, and edge test cases.
- Validating generated test cases against structured schemas.
- Evaluating acceptance-criteria coverage.
- Measuring test-case completeness.
- Identifying potentially duplicated test cases.
- Comparing generated test cases against manually curated gold labels.
- Evaluating generalization on requirements outside the original baseline dataset.
- Saving structured evaluation reports in JSON format.

The goal is to build an extensible AI-powered quality engineering platform while exploring LLM integration, structured output validation, evaluation techniques, and workflow orchestration.

## Key Features

### 1. Requirement Analysis

Uses deterministic Python-based logic to analyze requirement descriptions and acceptance criteria.

It identifies relevant actions, conditions, and expected behaviors to support downstream test generation.

### 2. LLM-Based Test Case Generation

Uses an LLM through OpenRouter to generate structured test cases from natural-language requirements.

The generation process supports:

- Positive test cases.
- Negative test cases.
- Boundary test cases.
- Edge test cases.

### 3. Structured Output Validation

Uses Pydantic to validate generated test cases.

Validation includes:

- Required field validation.
- Test-case structure validation.
- Unique test-case ID checks.
- Requirement ownership validation.
- Rejection of invalid or malformed generated output.
- One controlled retry is attempted when generated test cases fail validation, followed by revalidation of the corrected response.

### 4. Acceptance-Criteria Coverage Evaluation

Evaluates whether generated test cases cover individual acceptance criteria.

The evaluator uses deterministic text normalization, keyword matching, behavior classification, and specific matching rules.

### 5. Test-Case Completeness Evaluation

Checks whether generated test cases contain the required structural information:

- Title.
- Scenario.
- Preconditions.
- Steps.
- Test data.
- Expected result.

### 6. Duplicate Detection

Identifies potentially duplicated test cases using text similarity and additional checks.

### 7. Gold-Label Evaluation

Compares generated test-case mappings against manually curated expected mappings.

Calculates:

- True Positives (TP).
- False Positives (FP).
- False Negatives (FN).
- Precision.
- Recall.
- F1-score.

### 8. Generalization Evaluation

Evaluates the system on an additional requirement outside the original baseline dataset to examine how the evaluation pipeline handles an unseen requirement.

### 9. JSON Reports

Saves generated test cases and evaluation results in the `outputs/` directory for inspection and further analysis.

## Architecture

TestPilot AI currently follows a sequential, hybrid Python + LLM architecture.

```mermaid
flowchart TD
    A[User Requirement]
    B[CLI / FastAPI]
    C[Pydantic Validation]
    D[LangGraph Workflow]
    E[Requirement Analysis Node]
    F[Test Case Generation Node]
    G{Generation Successful?}
    H[Evaluation Node]
    I[Error Response]
    J[Evaluation Report]
    K[Structured JSON Response]

    A --> B --> C --> D
    D --> E --> F --> G
    G -->|Yes| H --> J --> K
    G -->|No| I
```

**Architecture note:** The workflow orchestrator invokes requirement analysis and test-case generation as separate operations. The test-case generator also invokes the requirement analyzer internally to prepare its generation context. The analysis is therefore currently performed more than once.

Gold-label evaluation is conditional on reference labels being available for the requirement.

## Workflow

The current execution flow is:

1. The user starts the application through the CLI.
2. The CLI collects the requirement ID, title, description, and acceptance criteria.
3. Pydantic validates the requirement structure.
4. The workflow orchestrator coordinates the processing steps.
5. The requirement analyzer examines the requirement using deterministic Python logic.
6. The test-case generator prepares a prompt and sends a request to an LLM through OpenRouter.
7. The LLM generates test cases in JSON format.
8. The response is parsed and validated against the Pydantic `TestCase` schema.
9. Additional checks validate unique test-case IDs and requirement ownership.
10. The evaluation engine evaluates the generated test cases.
11. The workflow returns the requirement analysis, generated test cases, and evaluation report.
12. The CLI saves the complete result as a JSON file in the `outputs/` directory.

## Technology Stack

| Area | Technology |
|---|---|
| Programming language | Python 3.12 |
| Data validation | Pydantic |
| LLM integration | OpenRouter |
| LLM SDK | OpenRouter Python SDK |
| Configuration management | Pydantic Settings |
| Environment variables | python-dotenv / `.env` |
| Data format | JSON |
| Testing framework | pytest |
| Text similarity | Jaccard similarity |
| Development environment | Python virtual environment |
| Workflow orchestration | LangGraph |
| Backend API | FastAPI |
| Containerization | Docker |
| CI/CD | GitHub Actions |

## Project Structure

```text
testpilot-ai/
│
├── app/
│   ├── api/
│   │   └── main.py                  # FastAPI application and REST endpoints
│   │
│   ├── schemas/
│   │   ├── api_response.py          # API response validation
│   │   ├── requirement.py           # Requirement Pydantic schema
│   │   └── test_case.py             # Generated test-case schema
│   │
│   ├── services/
│   │   ├── agent_graph.py           # LangGraph workflow definition
│   │   ├── agent_nodes.py           # Workflow node implementations
│   │   ├── agent_state.py           # Shared workflow state
│   │   ├── requirement_analyzer.py  # Requirement analysis
│   │   ├── test_case_generator.py   # LLM-based test generation
│   │   ├── llm_client.py            # OpenRouter integration
│   │   ├── workflow.py              # Workflow execution
│   │   ├── coverage_evaluator.py    # Acceptance criteria coverage
│   │   ├── completeness_evaluator.py # Test-case completeness
│   │   ├── duplicate_detector.py    # Duplicate test detection
│   │   ├── gold_label_evaluator.py  # Gold-label evaluation
│   │   ├── dataset_evaluator.py     # Dataset evaluation
│   │   ├── evaluation_report.py     # Evaluation report generation
│   │   ├── dataset_loader.py       # Baseline dataset loading
│   │   ├── generalization_loader.py # Generalization dataset loading
│   │   ├── logger.py               # Application logging
│   │   └── __init__.py
│   │
│   ├── config.py                    # Application configuration
│   └── main.py                      # CLI entry point
│
├── data/
│   └── evaluation/
│       ├── requirements.json        # Baseline requirements
│       ├── gold_labels.json         # Expected test-case labels
│       └── generalization_requirements.json
│
├── outputs/
│   ├── consolidated_evaluation_report.json
│   ├── dataset_evaluation_report.json
│   ├── generalization_evaluation_report.json
│   ├── product_search_coverage_re_evaluated.json
│   └── baseline evaluation reports
│
├── scripts/
│   ├── evaluate_dataset.py
│   ├── evaluate_generalization.py
│   ├── refresh_evaluation_reports.py
│   └── re_evaluate_product_search.py
│
├── tests/
│   ├── integration/
│   │   └── test_llm_generation.py
│   ├── test_api.py
│   ├── test_completeness_evaluator.py
│   ├── test_coverage_evaluator.py
│   ├── test_dataset_evaluator.py
│   ├── test_dataset_loader.py
│   ├── test_duplicate_detector.py
│   ├── test_evaluate_dataset.py
│   ├── test_evaluation_report.py
│   ├── test_gold_label_evaluator.py
│   ├── test_logger.py
│   ├── test_requirement_analyzer.py
│   ├── test_requirement_schema.py
│   ├── test_test_case_generator.py
│   ├── test_test_case_schema.py
│   └── test_workflow.py
│
├── .github/
│   └── workflows/
│       └── tests.yml               # GitHub Actions CI
│
├── Dockerfile
├── .dockerignore
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Setup and Installation

### Prerequisites

- Python 3.12 or compatible version.
- An OpenRouter API key.
- Internet connectivity for LLM requests.

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd testpilot-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=your-free-model-name:free
```

The configured model must use a free model identifier ending in `:free`, as required by the current LLM client configuration.

Do not commit `.env` or expose API keys in source code.

## Running TestPilot AI

Start the CLI application from the project root:

```bash
python -m app.main
```

Enter the requested information:

- Requirement ID.
- Requirement title.
- Requirement description.
- Acceptance criteria.

Enter `done` when all acceptance criteria have been provided.

The application executes the workflow and saves the result in:

```text
outputs/<requirement_id>_test_results.json
```

## Evaluation Approach

TestPilot AI uses multiple evaluation dimensions rather than relying only on the generated output.

### 1. Coverage Evaluation

Measures whether generated test cases are linked to individual acceptance criteria.

The evaluator uses:

- Text normalization.
- Keyword matching.
- Synonym mapping.
- Behavior classification.
- Specific behavior matching rules.
- A configured matching threshold.

Coverage percentage is calculated using the number of covered acceptance criteria relative to the total acceptance criteria.

### 2. Completeness Evaluation

Checks six structural conditions for each test case:

1. Non-empty title.
2. Non-empty scenario.
3. Preconditions represented as a list.
4. Non-empty test steps.
5. Test data represented as a dictionary.
6. Non-empty expected result.

Each condition contributes equally to the completeness score.

### 3. Duplicate Detection

Uses Jaccard similarity on normalized test-case text.

Test cases are compared within the same requirement. A configured similarity threshold is used to identify potentially duplicated pairs.

### 4. Gold-Label Evaluation

Compares predicted acceptance-criteria/test-case mappings with manually curated reference mappings.

It calculates precision, recall, and F1-score from TP, FP, and FN.

Gold-label metrics are available only when reference mappings exist for the evaluated requirement.

## Evaluation Results

The following results were obtained during local development and evaluation.

### Baseline Dataset

| Metric | Result |
|---|---:|
| Total requirements | 3 |
| Total test cases | 24 |
| Requirement coverage | 100% |
| Average completeness | 100% |
| Duplicate rate | 0% |

Each baseline requirement generated eight test cases.

The baseline gold-label evaluations achieved 100% precision, recall, and F1-score for the configured reference mappings.

### Generalization Evaluation

| Metric | Result |
|---|---:|
| Requirement | REQ-SEARCH-001 |
| Requirement title | Product Search |
| Generated test cases | 8 |
| Acceptance criteria meeting coverage threshold | 4/4 |
| Coverage | 100% |
| Completeness | 100% |
| Duplicate rate | 0% |

Gold-label precision, recall, and F1-score are not reported for Product Search because manually curated gold labels are not configured for that requirement.


### Unit Test Results

Latest local non-integration test execution:

```text
55 passed, 1 deselected
```

The deselected test is the LLM integration test, which is excluded from the non-integration test run to avoid external LLM API calls during routine testing.

Run the non-integration test suite:

```bash
python -m pytest -v -m "not integration"
```

Run the full test suite, including the LLM integration test, when an actual API integration test is required:

```bash
python -m pytest -v
```

The full test suite requires a valid OpenRouter API key and a configured free model. The integration test makes an external LLM API request and may be subject to provider rate limits.


## Design Decisions

### Why use a hybrid Python + LLM approach?

Not every task requires an LLM.

Deterministic Python logic is suitable for predictable operations such as requirement analysis, schema validation, and metric calculation.

LLMs are useful for generating varied test scenarios from natural-language requirements.

Combining both approaches helps balance flexibility with predictable validation.

### Why use Pydantic?

LLM responses can contain malformed or unexpected data.

Pydantic provides schema-based validation and helps ensure that generated test cases follow a defined structure before evaluation.

### Why use gold labels?

A coverage evaluator may produce incorrect mappings even when its overall coverage percentage looks high.

Manually curated expected mappings provide a reference for measuring false positives and false negatives.

This helps evaluate the evaluator itself rather than assuming that its output is always correct.

### Why evaluate generalization?

A system should not be evaluated only on the requirements used during initial development.

Testing an additional requirement helps examine whether the evaluation logic works beyond the original baseline examples.

## Error Handling

The current implementation includes several validation and failure checks:

- Empty LLM responses are rejected.
- Invalid JSON responses are rejected.
- Responses that are not JSON arrays are rejected.
- Pydantic validation errors are handled.
- Duplicate generated test-case IDs are rejected.
- Test cases associated with an incorrect requirement ID are rejected.
- CLI-level exceptions are caught and displayed.
- One controlled retry is attempted when generated test cases fail validation.
- If the retry also fails validation, the generation process returns an error.

These checks help prevent invalid generated data from entering the evaluation pipeline.

## Current Limitations

TestPilot AI is currently a V1 learning and portfolio project. While it includes a LangGraph-orchestrated workflow and FastAPI backend, several limitations remain:

- The CLI and REST API are available, but a dedicated web-based user interface has not been implemented.
- There is no database or persistent application state.
- Generated test cases are not executed against a real application.
- Coverage evaluation uses deterministic text and rule-based matching, not embeddings or a semantic model.
- Completeness measures structural fields, not the actual quality of test scenarios.
- Duplicate detection relies on text similarity and may miss semantically similar cases.
- Gold-label metrics depend on manually curated reference mappings.
- LLM output quality and availability depend on the selected model and API provider.
- The current workflow uses LangGraph for orchestration, but it is not an autonomous multi-agent system.
- Production-grade observability, distributed tracing, automated retries, and production deployment are not yet implemented.

Docker configuration and GitHub Actions CI are available, but production deployment and operational monitoring are outside the current scope.

The reported evaluation metrics should therefore be interpreted within the scope of the implemented evaluation rules, rather than as proof of real-world functional test coverage.

## Roadmap

### Phase 1: Core V1 Pipeline — Completed
- Requirement analysis.
- LLM-based test-case generation.
- Pydantic validation.
- Coverage, completeness, and duplicate evaluation.
- Gold-label evaluation.
- Generalization evaluation.

### Phase 2: Interview-Ready Documentation — In Progress
- Architecture documentation.
- LangGraph workflow explanation.
- Design decisions and trade-offs.
- Evaluation methodology and results.
- Failure handling and limitations.
- Demo instructions.

### Phase 3: Backend API — Completed
- FastAPI application.
- REST endpoint for test-case generation.
- Request and response validation.
- API error handling.
- API endpoint tests.

### Phase 4: Agentic Workflow Orchestration — Completed
- LangGraph StateGraph implementation.
- Shared workflow state.
- Requirement analysis, generation, and evaluation nodes.
- Conditional routing based on generation success or failure.

### Phase 5: Development and CI Infrastructure — Initial Setup Completed
- Dockerfile and Docker ignore configuration.
- GitHub Actions automated test workflow.
- Automated non-integration test execution.
- Git and GitHub version control.

### Future Improvements
- Web-based user interface.
- Database and persistent execution history.
- More advanced semantic evaluation.
- Automated execution of generated test cases.
- Improved observability, tracing, and retry mechanisms.
- Production deployment and monitoring.
- More advanced agent capabilities and tool integration.

## Project Objective

TestPilot AI is intended to demonstrate practical AI engineering skills through a working project that combines Python development, LLM integration, structured output validation, evaluation design, and workflow orchestration.

The long-term objective is to evolve it into an extensible agentic software quality engineering platform.
