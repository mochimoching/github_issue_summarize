"""設定管理: .envからの環境変数読み込み"""

import os
from dotenv import load_dotenv

load_dotenv()


def get_github_token() -> str:
    token = os.getenv("GITHUB_TOKEN", "")
    if not token:
        raise ValueError("GITHUB_TOKEN が .env に設定されていません")
    return token


def get_anthropic_api_key() -> str:
    key = os.getenv("ANTHROPIC_API_KEY", "")
    if not key:
        raise ValueError("ANTHROPIC_API_KEY が .env に設定されていません")
    return key


def get_ollama_base_url() -> str:
    return os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


def get_default_repo_url() -> str | None:
    """デフォルトのリポジトリURLを取得（未設定ならNone）"""
    return os.getenv("GITHUB_REPO_URL") or None


def get_claude_default_model() -> str:
    return os.getenv("CLAUDE_DEFAULT_MODEL", "claude-opus-4-6")


def get_ollama_default_model() -> str:
    return os.getenv("OLLAMA_DEFAULT_MODEL", "llama3.1")


def get_copilot_default_model() -> str:
    return os.getenv("COPILOT_DEFAULT_MODEL", "gpt-4o")
