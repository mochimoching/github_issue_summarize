"""GitHub API連携: Issue取得"""

import re
import requests
from config import get_github_token

API_BASE = "https://api.github.com"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {get_github_token()}",
        "Accept": "application/vnd.github.v3+json",
    }


def parse_repo_url(url: str) -> tuple[str, str]:
    """リポジトリURLからowner, repoを抽出する"""
    m = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if not m:
        raise ValueError(f"無効なリポジトリURL: {url}")
    return m.group(1), m.group(2)


def get_issue(owner: str, repo: str, number: int) -> dict:
    """単一Issueを取得"""
    url = f"{API_BASE}/repos/{owner}/{repo}/issues/{number}"
    resp = requests.get(url, headers=_headers())
    resp.raise_for_status()
    return resp.json()


def get_issue_comments(owner: str, repo: str, number: int) -> list[dict]:
    """Issueのコメントを全件取得（ページネーション対応）"""
    comments = []
    page = 1
    while True:
        url = f"{API_BASE}/repos/{owner}/{repo}/issues/{number}/comments"
        resp = requests.get(url, headers=_headers(), params={"page": page, "per_page": 100})
        resp.raise_for_status()
        data = resp.json()
        if not data:
            break
        comments.extend(data)
        page += 1
    return comments


def get_issues(owner: str, repo: str, state: str = "open", label: str | None = None) -> list[dict]:
    """リポジトリのIssue一覧を取得（ページネーション対応）"""
    issues = []
    page = 1
    while True:
        params: dict = {"state": state, "page": page, "per_page": 100}
        if label:
            params["labels"] = label
        url = f"{API_BASE}/repos/{owner}/{repo}/issues"
        resp = requests.get(url, headers=_headers(), params=params)
        resp.raise_for_status()
        data = resp.json()
        if not data:
            break
        # PRを除外（IssueAPIはPRも返すため）
        issues.extend(item for item in data if "pull_request" not in item)
        page += 1
    return issues


def fetch_issue_with_comments(owner: str, repo: str, number: int) -> dict:
    """Issueとコメントをまとめて取得"""
    issue = get_issue(owner, repo, number)
    comments = get_issue_comments(owner, repo, number)
    return {
        "number": issue["number"],
        "title": issue.get("title", ""),
        "body": issue.get("body", "") or "",
        "user": issue["user"]["login"],
        "created_at": issue["created_at"][:10],
        "labels": [lbl["name"] for lbl in issue.get("labels", [])],
        "state": issue["state"],
        "url": issue["html_url"],
        "owner": owner,
        "repo": repo,
        "comments": [
            {
                "user": c["user"]["login"],
                "created_at": c["created_at"][:10],
                "body": c.get("body", "") or "",
            }
            for c in comments
        ],
    }
