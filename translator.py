"""翻訳のプロンプト管理と実行"""

import os
from llm.base import LLMProvider

_GUIDELINE_PATH = os.path.join(os.path.dirname(__file__), "TRANSLATION_GUIDELINE.md")


def _load_guideline() -> str:
    """翻訳ガイドラインを読み込む"""
    with open(_GUIDELINE_PATH, "r", encoding="utf-8") as f:
        return f.read()


TRANSLATE_PROMPT = """\
あなたは技術文書の翻訳に特化した翻訳アシスタントです。

以下の翻訳ガイドラインに厳密に従って、GitHub Issueの内容を日本語に翻訳してください。
翻訳結果のみを出力してください。

=== 翻訳ガイドライン ===
{guideline}

=== 翻訳対象 ===
{content}"""


def translate_raw(provider: LLMProvider, raw_content: str) -> str:
    """Rawファイルの内容を翻訳ガイドラインに従って日本語に翻訳する"""
    guideline = _load_guideline()
    return provider.generate(
        TRANSLATE_PROMPT.format(guideline=guideline, content=raw_content)
    )
