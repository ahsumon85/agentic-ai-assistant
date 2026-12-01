"""Build a LangChain chat model from the environment. FR-013."""

from agentic_assistant.config import Settings


class LLMConfigError(RuntimeError):
    """Raised when the selected provider has no API key."""


def build_chat_model(settings: Settings):
    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise LLMConfigError(
                "LLM is not configured. Set OPENAI_API_KEY or switch LLM_PROVIDER."
            )
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0,
        )
    if settings.llm_provider == "gemini":
        if not settings.google_api_key:
            raise LLMConfigError(
                "LLM is not configured. Set GOOGLE_API_KEY or switch LLM_PROVIDER."
            )
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.google_api_key,
            temperature=0,
        )
    raise LLMConfigError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")
