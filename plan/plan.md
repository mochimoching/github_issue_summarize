# GitHub Issue 翻訳・要約 CLIツール 実装プラン

## Context

GitHub Issueの内容を日本語に翻訳し、さらに要約するPython CLIツールを作成する。
AI APIはClaude APIとOllama（ローカルLLM）を利用者が都度選択可能にする。
**翻訳と要約は独立したサブコマンドとし、それぞれ別のMarkdownファイルに出力する。両方を一度に実行するサブコマンドも用意する。**

## アーキテクチャ

```
github_issue_summarize/
├── main.py                  # CLIエントリーポイント (argparse + サブコマンド)
├── github_client.py         # GitHub API連携 (Issue取得)
├── llm/
│   ├── __init__.py
│   ├── base.py              # LLMプロバイダーの基底クラス
│   ├── claude_provider.py   # Claude API実装
│   └── ollama_provider.py   # Ollama API実装
├── translator.py            # 翻訳のプロンプト管理と実行
├── summarizer.py            # 要約のプロンプト管理と実行
├── output.py                # Markdown出力生成
├── config.py                # 設定管理 (.envからの読み込み)
├── .env.example             # 環境変数テンプレート
└── requirements.txt         # 依存パッケージ
```

## 機能仕様

### 1. サブコマンド体系

3つのサブコマンドを提供:

| サブコマンド | 説明 | 出力ファイル |
|-------------|------|-------------|
| `translate` | Issue本文・コメントを日本語に翻訳 | `*_translate.md` |
| `summarize` | Issueの内容を日本語で要約 | `*_summary.md` |
| `both`      | 翻訳と要約を一括実行 | `*_translate.md` + `*_summary.md` の2ファイル |

### 2. コマンド例

```bash
# --- 翻訳のみ ---
python main.py translate --url https://github.com/owner/repo/issues/123 --llm claude
python main.py translate --repo owner/repo --llm ollama

# --- 要約のみ ---
python main.py summarize --url https://github.com/owner/repo/issues/123 --llm claude
python main.py summarize --repo owner/repo --label bug --state open --llm ollama

# --- 翻訳 + 要約を一括実行 ---
python main.py both --url https://github.com/owner/repo/issues/123 --llm claude
python main.py both --repo owner/repo --llm ollama --model gemma2
```

### 3. 共通オプション

| オプション | 説明 | 必須 |
|-----------|------|------|
| `--url <URL>` | 単一IssueのURL（`--repo`と排他） | ※どちらか必須 |
| `--repo <owner/repo>` | リポジトリ一括処理（`--url`と排他） | ※どちらか必須 |
| `--llm <claude\|ollama>` | 使用するLLM | 必須 |
| `--model <name>` | Ollamaのモデル名 | 任意（デフォルト: `llama3.1`） |
| `--label <name>` | ラベルでフィルタ（`--repo`時のみ） | 任意 |
| `--state <open\|closed\|all>` | 状態フィルタ（`--repo`時のみ） | 任意（デフォルト: `open`） |
| `--output-dir <path>` | 出力先ディレクトリ | 任意（デフォルト: `output/`） |

### 4. 出力ファイル命名規則

**単一Issue**:
- 翻訳: `output/<repo>_issue_<番号>_translate.md`
- 要約: `output/<repo>_issue_<番号>_summary.md`

**リポジトリ一括**:
- 翻訳: `output/<repo>_issues_translate.md`（全Issueの翻訳を1ファイルにまとめる）
- 要約: `output/<repo>_issues_summary.md`（全Issueの要約を1ファイルにまとめる）

### 5. 出力フォーマット

#### 翻訳ファイル (`*_translate.md`)

```markdown
# Issue #123: [翻訳済みタイトル]

- **リポジトリ**: owner/repo
- **作成者**: @username
- **作成日**: 2024-01-15
- **ラベル**: bug, critical
- **状態**: open
- **元のURL**: https://github.com/owner/repo/issues/123

## 本文（翻訳）
[Issue本文の日本語翻訳]

## コメント
### コメント #1 (@user2 - 2024-01-16)
[コメントの日本語翻訳]

### コメント #2 (@user3 - 2024-01-17)
[コメントの日本語翻訳]
```

#### 要約ファイル (`*_summary.md`)

```markdown
# Issue #123: [翻訳済みタイトル]

- **リポジトリ**: owner/repo
- **作成者**: @username
- **作成日**: 2024-01-15
- **ラベル**: bug, critical
- **状態**: open
- **元のURL**: https://github.com/owner/repo/issues/123

## 要約
[3〜5行の日本語要約。Issue本文とコメントの流れを含む]
```

### 6. 設定（.env）

```
GITHUB_TOKEN=ghp_xxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxx
OLLAMA_BASE_URL=http://localhost:11434
```

## 技術詳細

### 依存パッケージ (requirements.txt)

```
requests
anthropic
python-dotenv
```

### GitHub Issue取得 (github_client.py)

- `GET /repos/{owner}/{repo}/issues/{number}` で単一Issue取得
- `GET /repos/{owner}/{repo}/issues` で一覧取得（ページネーション対応）
- `GET /repos/{owner}/{repo}/issues/{number}/comments` でコメント取得
- ヘッダーに `Authorization: Bearer {GITHUB_TOKEN}` を設定

### LLMプロバイダー (llm/)

**基底クラス**:
```python
class LLMProvider:
    def generate(self, prompt: str) -> str: ...
```

**Claude**: `anthropic` SDKで `messages.create()` を呼び出し
**Ollama**: `POST http://localhost:11434/api/generate` にリクエスト

### プロンプト設計

**翻訳プロンプト (translator.py)**:
```
以下のGitHub Issueの内容を日本語に翻訳してください。
技術用語はそのまま残し、文脈に沿った自然な日本語にしてください。

タイトル: {title}
本文: {body}
```

**要約プロンプト (summarizer.py)**:
```
以下のGitHub Issueの内容を日本語で3〜5行に要約してください。
問題の概要、原因（判明している場合）、提案されている解決策を含めてください。

タイトル: {title}
本文: {body}
コメント: {comments}
```

### main.py のサブコマンド構造

```python
parser = argparse.ArgumentParser()
subparsers = parser.add_subparsers(dest="command")

# 各サブコマンドに共通オプションを追加
for name in ["translate", "summarize", "both"]:
    sp = subparsers.add_parser(name)
    # 共通オプション追加...

# bothコマンドはtranslate + summarizeを順次実行
```

## 実装順序

1. **config.py** - .env読み込み、設定管理
2. **github_client.py** - GitHub API連携（Issue取得）
3. **llm/base.py + claude_provider.py** - Claude APIプロバイダー
4. **llm/ollama_provider.py** - Ollamaプロバイダー
5. **translator.py** - 翻訳プロンプト管理・実行
6. **summarizer.py** - 要約プロンプト管理・実行
7. **output.py** - Markdown出力生成（翻訳用・要約用テンプレート）
8. **main.py** - サブコマンドパース・全体制御

## 検証方法

1. `.env` にGITHUB_TOKENとANTHROPIC_API_KEYを設定
2. 翻訳のみ: `python main.py translate --url https://github.com/python/cpython/issues/1 --llm claude` → `*_translate.md` が生成されることを確認
3. 要約のみ: `python main.py summarize --url https://github.com/python/cpython/issues/1 --llm claude` → `*_summary.md` が生成されることを確認
4. 両方実行: `python main.py both --url https://github.com/python/cpython/issues/1 --llm claude` → 2ファイルが生成されることを確認
5. 一括処理: `python main.py both --repo python/cpython --llm claude --label "type-bug" --state open`
6. Ollama: `python main.py translate --url <URL> --llm ollama --model llama3.1`
