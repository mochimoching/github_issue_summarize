"""GitHub Issue 翻訳・要約 CLIツール"""

import argparse
import sys

from config import get_default_repo_url
from github_client import parse_repo_url, fetch_issue_with_comments, get_issues
from llm import create_provider
from translator import translate_raw
from summarizer import summarize_raw
from output import (
    write_raw,
    get_raw_filepath,
    find_raw_files,
    read_raw_file,
    parse_raw_filename,
    write_translate,
    write_summary,
)


def resolve_repo(args, parser: argparse.ArgumentParser) -> tuple[str, str]:
    """--repo またはデフォルト設定から owner, repo を解決する"""
    repo_url = args.repo
    if not repo_url:
        repo_url = get_default_repo_url()
        if not repo_url:
            parser.error("--repo を指定してください（または .env に GITHUB_REPO_URL を設定）")
        print(f"設定ファイルのデフォルトリポジトリを使用: {repo_url}")
    return parse_repo_url(repo_url)


# ============================================================
# download: GitHub APIからIssue原文をダウンロード
# ============================================================

def run_download(args, parser: argparse.ArgumentParser) -> None:
    owner, repo = resolve_repo(args, parser)

    if args.number:
        print(f"Issue #{args.number} を取得中... ({owner}/{repo})")
        issue = fetch_issue_with_comments(owner, repo, args.number)
        path = write_raw(issue, args.output_dir)
        print(f"ダウンロード完了: {path}")
    else:
        print(f"Issue一覧を取得中... ({owner}/{repo})")
        issues = get_issues(owner, repo, state=args.state, label=args.label)
        print(f"{len(issues)} 件のIssueを取得しました")
        for issue_item in issues:
            number = issue_item["number"]
            print(f"  Issue #{number} を取得中...")
            issue = fetch_issue_with_comments(owner, repo, number)
            path = write_raw(issue, args.output_dir)
            print(f"  保存: {path}")
        print("ダウンロード完了")


# ============================================================
# translate: Rawファイルを読み込んで翻訳
# ============================================================

def run_translate(args, parser: argparse.ArgumentParser) -> None:
    _owner, repo = resolve_repo(args, parser)
    provider = create_provider(args.llm, args.model)

    if args.number:
        filepath = get_raw_filepath(repo, args.number, args.output_dir)
        print(f"Rawファイル読み込み: {filepath}")
        raw_content = read_raw_file(filepath)
        print(f"Issue #{args.number} を翻訳中...")
        translated = translate_raw(provider, raw_content)
        path = write_translate(translated, repo, args.number, args.output_dir, provider.model)
        print(f"翻訳完了: {path}")
    else:
        raw_files = find_raw_files(repo, args.output_dir)
        if not raw_files:
            print(f"エラー: Rawファイルが見つかりません。先に download を実行してください。")
            sys.exit(1)
        print(f"{len(raw_files)} 件のRawファイルを翻訳します")
        for filepath in raw_files:
            number = parse_raw_filename(filepath)
            print(f"  Issue #{number} を翻訳中...")
            raw_content = read_raw_file(filepath)
            translated = translate_raw(provider, raw_content)
            path = write_translate(translated, repo, number, args.output_dir, provider.model)
            print(f"  保存: {path}")
        print("翻訳完了")


# ============================================================
# summarize: Rawファイルを読み込んで要約
# ============================================================

def run_summarize(args, parser: argparse.ArgumentParser) -> None:
    _owner, repo = resolve_repo(args, parser)
    provider = create_provider(args.llm, args.model)

    if args.number:
        filepath = get_raw_filepath(repo, args.number, args.output_dir)
        print(f"Rawファイル読み込み: {filepath}")
        raw_content = read_raw_file(filepath)
        print(f"Issue #{args.number} を要約中...")
        summary = summarize_raw(provider, raw_content)
        path = write_summary(summary, repo, args.number, args.output_dir, provider.model)
        print(f"要約完了: {path}")
    else:
        raw_files = find_raw_files(repo, args.output_dir)
        if not raw_files:
            print(f"エラー: Rawファイルが見つかりません。先に download を実行してください。")
            sys.exit(1)
        print(f"{len(raw_files)} 件のRawファイルを要約します")
        for filepath in raw_files:
            number = parse_raw_filename(filepath)
            print(f"  Issue #{number} を要約中...")
            raw_content = read_raw_file(filepath)
            summary = summarize_raw(provider, raw_content)
            path = write_summary(summary, repo, number, args.output_dir, provider.model)
            print(f"  保存: {path}")
        print("要約完了")


# ============================================================
# all: download → translate → summarize を順次実行
# ============================================================

def run_all(args, parser: argparse.ArgumentParser) -> None:
    print("=== ダウンロード ===")
    run_download(args, parser)
    print()
    print("=== 翻訳 ===")
    run_translate(args, parser)
    print()
    print("=== 要約 ===")
    run_summarize(args, parser)


# ============================================================
# CLI定義
# ============================================================

def add_common_args(parser: argparse.ArgumentParser, need_llm: bool = True) -> None:
    """サブコマンド共通のオプションを追加"""
    parser.add_argument("--repo", default=None, help="リポジトリURL（省略時は.envのGITHUB_REPO_URLを使用）")
    parser.add_argument("--number", type=int, default=None, help="特定のIssue番号（省略時は全Issue一括処理）")
    parser.add_argument("--label", default=None, help="ラベルでフィルタ（一括処理時のみ）")
    parser.add_argument("--state", default="open", choices=["open", "closed", "all"], help="状態フィルタ（一括処理時のみ）")
    parser.add_argument("--output-dir", default="output", help="出力先ディレクトリ (デフォルト: output/)")
    if need_llm:
        parser.add_argument("--llm", default="ollama", choices=["claude", "ollama", "copilot"], help="使用するLLM (デフォルト: ollama)")
        parser.add_argument("--model", default=None, help="LLMのモデル名（省略時は.envのデフォルト値を使用）")


def main():
    parser = argparse.ArgumentParser(
        description="GitHub Issue 翻訳・要約 CLIツール"
    )
    subparsers = parser.add_subparsers(dest="command")

    sp_download = subparsers.add_parser("download", help="Issue原文をダウンロード")
    add_common_args(sp_download, need_llm=False)

    sp_translate = subparsers.add_parser("translate", help="ダウンロード済みIssueを日本語に翻訳")
    add_common_args(sp_translate, need_llm=True)

    sp_summarize = subparsers.add_parser("summarize", help="ダウンロード済みIssueを日本語で要約")
    add_common_args(sp_summarize, need_llm=True)

    sp_all = subparsers.add_parser("all", help="ダウンロード→翻訳→要約を一括実行")
    add_common_args(sp_all, need_llm=True)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {
        "download": run_download,
        "translate": run_translate,
        "summarize": run_summarize,
        "all": run_all,
    }
    commands[args.command](args, parser)


if __name__ == "__main__":
    main()
