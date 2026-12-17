from app.schemas.requirement import Requirement
from app.services.workflow import run_testpilot
from fastapi import FastAPI, HTTPException
from app.schemas.api_response import TestPilotResponse
from fastapi import FastAPI

app = FastAPI(
    title="TestPilot AI API",
    description="AI-powered Software Quality Engineering Platform",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Welcome to TestPilot AI API",
        "status": "running",
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "TestPilot AI",
    }


@app.post(
    "/api/v1/test-cases/generate",
    response_model=TestPilotResponse,
    )
def generate_test_cases_endpoint(requirement: Requirement):
    try:
        result = run_testpilot(requirement)
        return result

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Test case generation failed. Please try again later.",
        )