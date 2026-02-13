# GitHub Issue 翻訳・要約 CLIツール

GitHub Issueの内容をダウンロードし、LLM（Claude / Ollama / GitHub Copilot）を使って日本語への翻訳・要約を行うPython CLIツールです。

## 機能

| サブコマンド | 説明 | LLM使用 |
|---|---|---|
| `download` | Issue原文（本文+全コメント）をMarkdownファイルにダウンロード | 不要 |
| `translate` | ダウンロード済みの原文を日本語に翻訳 | 必要 |
| `summarize` | ダウンロード済みの原文を日本語で3〜5行に要約 | 必要 |
| `all` | 上記3つを順次実行（ダウンロード→翻訳→要約） | 必要 |

- `translate` / `summarize` は `download` で保存された `*_raw.md` ファイルを入力として使用します
- 出力はIssue 1つにつき1ファイルです

## セットアップ

### 1. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定

`.env.example` をコピーして `.env` を作成し、各値を設定してください。

```bash
cp .env.example .env
```

```
GITHUB_TOKEN=ghp_xxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxx
OLLAMA_BASE_URL=http://localhost:11434
GITHUB_REPO_URL=https://github.com/owner/repo
CLAUDE_DEFAULT_MODEL=claude-opus-4-6
OLLAMA_DEFAULT_MODEL=llama3.1
COPILOT_DEFAULT_MODEL=gpt-4o
```

| 変数 | 説明 | 必須 |
|---|---|---|
| `GITHUB_TOKEN` | GitHub Personal Access Token | 必須 |
| `ANTHROPIC_API_KEY` | Anthropic API Key（Claude使用時） | Claude使用時に必須 |
| `OLLAMA_BASE_URL` | OllamaサーバーのURL | 任意（デフォルト: `http://localhost:11434`） |
| `GITHUB_REPO_URL` | デフォルトの対象リポジトリURL | 任意（`--repo` 省略時に使用） |
| `CLAUDE_DEFAULT_MODEL` | Claudeのデフォルトモデル | 任意（デフォルト: `claude-opus-4-6`） |
| `OLLAMA_DEFAULT_MODEL` | Ollamaのデフォルトモデル | 任意（デフォルト: `llama3.1`） |
| `COPILOT_DEFAULT_MODEL` | GitHub Copilotのデフォルトモデル | 任意（デフォルト: `gpt-4o`） |

## Ollamaサーバーのセットアップ（Docker）

Ollamaを使用する場合、Dockerでサーバーを構築できます。

### 起動

```bash
docker compose up -d
```

### モデルのダウンロード

```bash
docker exec ollama ollama pull llama3.1
```

### GPU（NVIDIA）を使用する場合

`docker-compose.yml` 内の `deploy` セクションのコメントを外してください。

### 停止

```bash
docker compose down
```

データは `ollama_data` ボリュームに永続化されるため、コンテナを再起動してもモデルの再ダウンロードは不要です。

## 使い方

### 基本的な流れ

```bash
# Step 1: Issue原文をダウンロード
python main.py download --number 123

# Step 2: 翻訳（Step 1の出力ファイルを入力として使用）
python main.py translate --number 123 --llm claude

# Step 3: 要約（Step 1の出力ファイルを入力として使用）
python main.py summarize --number 123 --llm claude
```

または一括実行:

```bash
# ダウンロード→翻訳→要約を一度に実行
python main.py all --number 123 --llm claude
```

### サブコマンド詳細

#### download - Issue原文のダウンロード

```bash
# 特定のIssueをダウンロード
python main.py download --number 123

# リポジトリのopenなIssueを全件ダウンロード
python main.py download

# closedなIssueのみダウンロード
python main.py download --state closed

# 特定ラベルのIssueのみダウンロード
python main.py download --label bug --state open
```

#### translate - 翻訳

```bash
# 特定Issueを翻訳（Claudeを使用）
python main.py translate --number 123 --llm claude

# ダウンロード済みの全Issueを翻訳（Ollamaを使用）
python main.py translate --llm ollama

# GitHub Copilotを使用
python main.py translate --number 123 --llm copilot

# モデルを指定して翻訳
python main.py translate --number 123 --llm claude --model claude-sonnet-4-5-20250929
python main.py translate --number 123 --llm ollama --model gemma2
python main.py translate --number 123 --llm copilot --model gpt-4o-mini
```

#### summarize - 要約

```bash
# 特定Issueを要約
python main.py summarize --number 123 --llm claude

# ダウンロード済みの全Issueを要約
python main.py summarize --llm ollama
```

#### all - 一括実行

```bash
# 特定Issueに対してダウンロード→翻訳→要約
python main.py all --number 123 --llm claude

# リポジトリの全openなIssueに対して一括実行
python main.py all --llm claude

# ラベル・状態を指定して一括実行
python main.py all --llm ollama --label bug --state closed
```

### 共通オプション

| オプション | 説明 | デフォルト |
|---|---|---|
| `--repo <URL>` | 対象リポジトリのURL | `.env` の `GITHUB_REPO_URL` |
| `--number <N>` | 特定のIssue番号 | 省略時は全Issue一括処理 |
| `--state <open\|closed\|all>` | Issue状態フィルタ（一括処理時） | `open` |
| `--label <name>` | ラベルフィルタ（一括処理時） | なし |
| `--output-dir <path>` | 出力先ディレクトリ | `output/` |
| `--llm <claude\|ollama\|copilot>` | 使用するLLM（translate/summarize/all時） | - |
| `--model <name>` | LLMのモデル名 | `.env` のデフォルトモデル |

## 出力ファイル

Issue 1つにつき、各モードで1ファイルが出力されます。

| ファイル | 内容 |
|---|---|
| `<repo>_issue_<N>_raw.md` | Issue原文（本文+全コメント） |
| `<repo>_issue_<N>_translate.md` | 日本語翻訳 |
| `<repo>_issue_<N>_summary.md` | 日本語要約（3〜5行） |

### 出力例

```
output/
├── myrepo_issue_10_raw.md
├── myrepo_issue_10_translate.md
├── myrepo_issue_10_summary.md
├── myrepo_issue_20_raw.md
├── myrepo_issue_20_translate.md
└── myrepo_issue_20_summary.md
```

## ディレクトリ構成

```
github_issue_summarize/
├── main.py              # CLIエントリーポイント
├── config.py            # 設定管理（.env読み込み）
├── github_client.py     # GitHub API連携
├── translator.py        # 翻訳プロンプト管理・実行
├── summarizer.py        # 要約プロンプト管理・実行
├── output.py            # Markdown出力生成・読み込み
├── llm/
│   ├── __init__.py      # LLMプロバイダーファクトリ
│   ├── base.py          # 基底クラス
│   ├── claude_provider.py   # Claude API実装
│   ├── ollama_provider.py   # Ollama API実装
│   └── copilot_provider.py  # GitHub Copilot (GitHub Models API) 実装
├── .env.example         # 環境変数テンプレート
├── requirements.txt     # 依存パッケージ
├── docker-compose.yml   # Ollamaサーバー用Docker設定
└── README.md
```
