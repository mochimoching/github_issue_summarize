"""LLMプロバイダーの基底クラス"""

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """プロンプトを送信し、生成テキストを返す"""
        ...
