"""GitHub Copilot (GitHub Models API) プロバイダー"""

import requests
from llm.base import LLMProvider
from config import get_github_token

GITHUB_MODELS_ENDPOINT = "https://models.inference.ai.azure.com/chat/completions"


class CopilotProvider(LLMProvider):
    def __init__(self, model: str):
        self.model = model

    def generate(self, prompt: str) -> str:
        resp = requests.post(
            GITHUB_MODELS_ENDPOINT,
            headers={
                "Authorization": f"Bearer {get_github_token()}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
