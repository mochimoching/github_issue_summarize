"""Claude APIプロバイダー"""

import anthropic
from llm.base import LLMProvider
from config import get_anthropic_api_key


class ClaudeProvider(LLMProvider):
    def __init__(self, model: str):
        self.model = model
        self.client = anthropic.Anthropic(api_key=get_anthropic_api_key())

    def generate(self, prompt: str) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text
