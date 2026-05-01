"""
Web scraping tool — fetches a URL and extracts readable text for the knowledge base.

Supports plain HTML pages. For JavaScript-heavy sites, use a headless browser.
"""

import re
from pathlib import Path

import requests
from requests.exceptions import RequestException


def scrape_webpage_to_knowledge(
    url: str, filename: str | None = None, max_chars: int = 10000
) -> str:
    """
    Scrape a webpage and save the text content to the knowledge folder.
    Returns a summary of what was ingested.
    """
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": "DigitalTwin/1.0"})
        r.raise_for_status()
    except RequestException as e:
        return f"Error fetching {url}: {e}"

    text = _html_to_text(r.text)

    if not text.strip():
        return f"No readable text found at {url}"

    text = text[:max_chars]

    knowledge_dir = Path(__file__).parent.parent.parent / "knowledge"
    if filename is None:
        safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", url.split("//")[-1].split("/")[0])
        filename = f"web_{safe_name}.txt"

    output_path = knowledge_dir / filename
    output_path.write_text(
        f"Source: {url}\n\n{text}", encoding="utf-8"
    )

    return (
        f"Scraped {len(text)} characters from {url}. "
        f"Saved to {output_path.name}"
    )


def _html_to_text(html: str) -> str:
    """Strip HTML tags and extract readable text."""
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)
    except ImportError:
        pass

    # Fallback: crude HTML strip
    text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()
