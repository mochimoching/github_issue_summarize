"""要約のプロンプト管理と実行"""

import os
from llm.base import LLMProvider

_GUIDELINE_PATH = os.path.join(os.path.dirname(__file__), "SUMMARY_GUIDELINE.md")


def _load_guideline() -> str:
    """要約ガイドラインを読み込む"""
    with open(_GUIDELINE_PATH, "r", encoding="utf-8") as f:
        return f.read()


SUMMARIZE_PROMPT = """\
あなたは技術文書の要約に特化したアシスタントです。

以下の要約ガイドラインに厳密に従って、GitHub Issueの内容を日本語で要約してください。

重要な注意事項:
- 要約結果のみをMarkdownテキストとして出力してください
- コードブロック（```markdown 等）で囲まないでください
- ドキュメント生成日時の行は出力しないでください（別途自動付与されます）

=== 要約ガイドライン ===
{guideline}

=== 要約対象 ===
{content}"""


def summarize_raw(provider: LLMProvider, raw_content: str) -> str:
    """Rawファイルの内容を要約ガイドラインに従って日本語で要約する"""
    guideline = _load_guideline()
    return provider.generate(
        SUMMARIZE_PROMPT.format(guideline=guideline, content=raw_content)
    )
