"""Markdown出力生成・読み込み"""

import os
import glob
import re
from datetime import date


def _ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def _generation_header(model_name: str) -> str:
    """LLM生成ファイルの先頭に付与するヘッダーを生成"""
    today = date.today()
    return f"（このドキュメントは{model_name}によって{today.year}年{today.month:02d}月{today.day:02d}日に生成されました）\n\n"


# ============================================================
# Raw (原文ダウンロード) フォーマット
# ============================================================

def format_raw(issue: dict) -> str:
    """Issue原文をMarkdown形式に変換"""
    labels = ", ".join(issue["labels"]) if issue["labels"] else "なし"
    md = f"""# Issue #{issue['number']}: {issue['title']}

- **リポジトリ**: {issue['owner']}/{issue['repo']}
- **作成者**: @{issue['user']}
- **作成日**: {issue['created_at']}
- **ラベル**: {labels}
- **状態**: {issue['state']}
- **元のURL**: {issue['url']}

## 本文

{issue['body'] if issue['body'].strip() else '（本文なし）'}"""

    if issue["comments"]:
        md += "\n\n## コメント\n"
        for i, comment in enumerate(issue["comments"], 1):
            md += f"\n### コメント #{i} (@{comment['user']} - {comment['created_at']})\n\n"
            md += comment["body"]

    md += "\n"
    return md


def write_raw(issue: dict, output_dir: str) -> str:
    """Issueの原文ファイルを書き出す"""
    _ensure_dir(output_dir)
    filename = f"{issue['repo']}_issue_{issue['number']}_raw.md"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(format_raw(issue))
    return filepath


# ============================================================
# Raw ファイル読み込み・検索
# ============================================================

def get_raw_filepath(repo: str, number: int, output_dir: str) -> str:
    """IssueのRawファイルパスを返す"""
    filename = f"{repo}_issue_{number}_raw.md"
    return os.path.join(output_dir, filename)


def find_raw_files(repo: str, output_dir: str) -> list[str]:
    """リポジトリの全Rawファイルを検索して返す"""
    pattern = os.path.join(output_dir, f"{repo}_issue_*_raw.md")
    return sorted(glob.glob(pattern))


def read_raw_file(filepath: str) -> str:
    """Rawファイルの内容を読み込む"""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def parse_raw_filename(filepath: str) -> int:
    """Rawファイル名からIssue番号を抽出する"""
    basename = os.path.basename(filepath)
    m = re.search(r"_issue_(\d+)_raw\.md$", basename)
    if not m:
        raise ValueError(f"無効なRawファイル名: {basename}")
    return int(m.group(1))


# ============================================================
# 翻訳ファイル出力
# ============================================================

def write_translate(translated_text: str, repo: str, number: int, output_dir: str, model_name: str) -> str:
    """Issueの翻訳ファイルを書き出す"""
    _ensure_dir(output_dir)
    filename = f"{repo}_issue_{number}_translate.md"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(_generation_header(model_name))
        f.write(translated_text)
    return filepath


# ============================================================
# 要約ファイル出力
# ============================================================

def write_summary(summary_text: str, repo: str, number: int, output_dir: str, model_name: str) -> str:
    """Issueの要約ファイルを書き出す"""
    _ensure_dir(output_dir)
    filename = f"{repo}_issue_{number}_summary.md"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(_generation_header(model_name))
        f.write(summary_text)
    return filepath
