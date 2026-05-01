"""
GitHub profile + repo scraper tool for the digital twin.
Pulls public repos, READMEs, and profile info into the knowledge base.
"""

import json
import os
import tempfile
from pathlib import Path

import requests

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")


def _headers() -> dict:
    h = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        h["Authorization"] = f"token {GITHUB_TOKEN}"
    return h


def _fetch_json(url: str) -> dict:
    r = requests.get(url, headers=_headers(), timeout=30)
    r.raise_for_status()
    return r.json()


def _fetch_text(url: str) -> str:
    r = requests.get(url, headers=_headers(), timeout=30)
    r.raise_for_status()
    return r.text


def scrape_github_profile(username: str) -> str:
    """Fetch a GitHub user's profile info and repos."""
    try:
        user = _fetch_json(f"https://api.github.com/users/{username}")
    except Exception as e:
        return f"Error fetching profile: {e}"

    lines = [
        f"GitHub Profile: {username}",
        f"Name: {user.get('name', 'N/A')}",
        f"Bio: {user.get('bio', 'N/A')}",
        f"Followers: {user.get('followers', 0)}",
        f"Public repos: {user.get('public_repos', 0)}",
        f"Blog: {user.get('blog', 'N/A')}",
        f"Location: {user.get('location', 'N/A')}",
        "",
    ]

    try:
        repos = _fetch_json(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=30"
        )
    except Exception as e:
        lines.append(f"Error fetching repos: {e}")
        return "\n".join(lines)

    lines.append("--- Repositories ---")
    for repo in repos:
        if repo.get("fork"):
            continue
        lines.append(
            f"  {repo['name']}: {repo.get('description', 'No description')} "
            f"({repo.get('language', 'N/A')}, {repo.get('stargazers_count', 0)} stars) "
            f"{repo['html_url']}"
        )

    return "\n".join(lines)


def scrape_repo_readme(username: str, repo: str) -> str:
    """Fetch a specific repo's README."""
    try:
        readme = _fetch_json(
            f"https://api.github.com/repos/{username}/{repo}/readme"
        )
        content = _fetch_text(readme["download_url"])
        # Truncate to reasonable size for embeddings
        return content[:5000]
    except Exception as e:
        return f"Error fetching README for {repo}: {e}"


def ingest_github_to_knowledge(
    username: str, knowledge_dir: str | None = None
) -> str:
    """
    Scrape a GitHub profile and save results to the knowledge folder.
    Returns a summary of what was ingested.
    """
    from pathlib import Path

    if knowledge_dir is None:
        knowledge_dir = str(
            Path(__file__).parent.parent.parent / "knowledge"
        )
    knowledge_path = Path(knowledge_dir)

    profile_text = scrape_github_profile(username)

    # Save profile summary
    (knowledge_path / f"github_{username}_profile.txt").write_text(
        profile_text, encoding="utf-8"
    )

    # Save each repo's README
    try:
        repos = _fetch_json(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=20"
        )
    except Exception:
        repos = []

    repo_count = 0
    for repo in repos:
        if repo.get("fork"):
            continue
        readme_text = scrape_repo_readme(username, repo["name"])
        if not readme_text.startswith("Error"):
            (knowledge_path / f"github_{username}_{repo['name']}_readme.txt").write_text(
                readme_text, encoding="utf-8"
            )
            repo_count += 1

    return f"Ingested {username}'s GitHub profile: {repo_count} repo READMEs saved to knowledge/"
