"""Ollama APIプロバイダー"""

import requests
from llm.base import LLMProvider
from config import get_ollama_base_url


class OllamaProvider(LLMProvider):
    def __init__(self, model: str = "llama3.1"):
        self.model = model
        self.base_url = get_ollama_base_url()

    def generate(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"
        resp = requests.post(
            url,
            json={"model": self.model, "prompt": prompt, "stream": False},
        )
        resp.raise_for_status()
        return resp.json()["response"]
