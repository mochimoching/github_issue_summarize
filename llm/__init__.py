from llm.base import LLMProvider
from llm.claude_provider import ClaudeProvider
from llm.ollama_provider import OllamaProvider
from llm.copilot_provider import CopilotProvider
from config import get_claude_default_model, get_ollama_default_model, get_copilot_default_model


def create_provider(llm_type: str, model: str | None = None) -> LLMProvider:
    """LLMプロバイダーを生成する"""
    if llm_type == "claude":
        return ClaudeProvider(model=model or get_claude_default_model())
    elif llm_type == "ollama":
        return OllamaProvider(model=model or get_ollama_default_model())
    elif llm_type == "copilot":
        return CopilotProvider(model=model or get_copilot_default_model())
    else:
        raise ValueError(f"未対応のLLMタイプ: {llm_type} ('claude', 'ollama', 'copilot' を指定)")
