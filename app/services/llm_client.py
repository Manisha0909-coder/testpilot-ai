
from openrouter import OpenRouter

from app.config import get_settings


def create_openrouter_client() -> OpenRouter:
    """Create an OpenRouter client using project settings."""

    settings = get_settings()

    # Prevent accidentally using a paid model.
    if not settings.openrouter_model.endswith(":free"):
        raise ValueError("TestPilot AI is configured for free models only.")

    return OpenRouter(
        api_key=settings.openrouter_api_key.get_secret_value()
    )
