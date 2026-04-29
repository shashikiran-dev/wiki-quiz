"""
Wikipedia Scraper Service
Uses requests + BeautifulSoup to extract structured content from Wikipedia pages.
No Wikipedia API is used — pure HTML scraping as required.
"""

import re
import requests
from bs4 import BeautifulSoup
from dataclasses import dataclass, field
from typing import Optional


# Browser-like headers to avoid being blocked
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

MAX_CONTENT_CHARS = 12000  # Limit chars sent to LLM to stay within token limits


@dataclass
class ScrapedArticle:
    title: str
    summary: str
    sections: list[str]
    full_text: str          # Cleaned text used for LLM input
    raw_html: str           # Raw HTML stored in DB (bonus)
    url: str


class WikipediaScraper:
    """Scrapes and parses a Wikipedia article page."""

    def validate_url(self, url: str) -> bool:
        """Check that the URL looks like a real Wikipedia article URL."""
        pattern = r"^https?://([\w-]+\.)?wikipedia\.org/wiki/[^:]+$"
        return bool(re.match(pattern, url))

    def fetch_page(self, url: str) -> tuple[str, str]:
        """
        Download the page HTML. Returns (html, final_url) after redirects.
        Raises ValueError on HTTP errors or non-Wikipedia URLs.
        """
        if not self.validate_url(url):
            raise ValueError(
                f"Invalid Wikipedia URL: '{url}'. "
                "Must match https://en.wikipedia.org/wiki/ARTICLE_NAME"
            )

        try:
            response = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
            response.raise_for_status()
        except requests.exceptions.Timeout:
            raise ConnectionError("Request to Wikipedia timed out. Please try again.")
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response else "unknown"
            raise ConnectionError(f"Wikipedia returned HTTP {status} for this URL.")
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Network error while fetching article: {e}")

        return response.text, response.url

    def parse(self, html: str, url: str) -> ScrapedArticle:
        """Parse HTML into structured article data."""
        soup = BeautifulSoup(html, "lxml")

        # ── Title ────────────────────────────────────────────────────────────
        title_tag = soup.find("h1", id="firstHeading")
        title = title_tag.get_text(strip=True) if title_tag else "Unknown"

        # ── Remove noise: navboxes, TOC, infoboxes, edit links, references ───
        for selector in [
            "table.navbox", "table.infobox", "div.navbox",
            "div#toc", "span.mw-editsection",
            "sup.reference", "div.reflist", "div.references",
            "table.wikitable",  # keep for text but remove the table tag
            "div.hatnote", "div.thumb",
        ]:
            for tag in soup.select(selector):
                tag.decompose()

        # ── Content div ──────────────────────────────────────────────────────
        content_div = soup.find("div", id="mw-content-text")
        if not content_div:
            raise ValueError("Could not find article content. This may not be a standard Wikipedia article.")

        # ── Summary (first <p> with substantial text) ────────────────────────
        summary = ""
        for p in content_div.find_all("p", recursive=True):
            text = p.get_text(strip=True)
            # Skip short paragraphs (likely empty or coordinate lines)
            if len(text) > 100:
                summary = self._clean_text(text)
                break

        # ── Section headings ─────────────────────────────────────────────────
        sections = []
        for heading in content_div.find_all(["h2", "h3"]):
            text = heading.get_text(strip=True)
            # Strip the [edit] artifacts
            text = re.sub(r"\[edit\]", "", text).strip()
            if text and text not in ("Contents", "References", "External links",
                                     "Notes", "Further reading", "See also"):
                sections.append(text)

        # ── Full text for LLM ─────────────────────────────────────────────────
        paragraphs = []
        for p in content_div.find_all("p"):
            text = self._clean_text(p.get_text(strip=True))
            if len(text) > 50:
                paragraphs.append(text)

        full_text = "\n\n".join(paragraphs)
        # Trim to token-safe length
        full_text = full_text[:MAX_CONTENT_CHARS]

        return ScrapedArticle(
            title=title,
            summary=summary,
            sections=sections[:20],   # Store top 20 sections
            full_text=full_text,
            raw_html=html,
            url=url,
        )

    def scrape(self, url: str) -> ScrapedArticle:
        """Public entry point: fetch + parse a Wikipedia URL."""
        html, final_url = self.fetch_page(url)
        return self.parse(html, final_url)

    @staticmethod
    def _clean_text(text: str) -> str:
        """Remove citation brackets like [1], [note 2], excess whitespace."""
        text = re.sub(r"\[\d+\]", "", text)       # [1], [23]
        text = re.sub(r"\[note \d+\]", "", text)   # [note 1]
        text = re.sub(r"\[.*?\]", "", text)         # any [...]
        text = re.sub(r"\s+", " ", text).strip()
        return text
