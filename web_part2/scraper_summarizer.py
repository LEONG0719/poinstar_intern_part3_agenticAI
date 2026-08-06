import re
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


MAX_CHARS_PER_CHUNK = 4500
MAX_SUMMARY_WORDS = 140
MAX_BULLETS = 5


@dataclass
class ScrapeSummaryResult:
    url: str
    title: str
    summary: str
    source_word_count: int
    fallback_used: bool
    error: str | None = None


def _validate_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL must start with http:// or https://")


def fetch_url(url: str, timeout: int = 12):
    _validate_url(url)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; AgenticDocumentAgent/1.0; "
            "+https://example.local)"
        )
    }

    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()

    content_type = response.headers.get("content-type", "")
    if "text/html" not in content_type and "application/xhtml" not in content_type:
        raise ValueError(f"Unsupported content type: {content_type or 'unknown'}")

    return response.text


def extract_main_text(html: str):
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg", "canvas", "iframe"]):
        tag.decompose()

    for selector in ["nav", "footer", "header", "aside", "form"]:
        for tag in soup.select(selector):
            tag.decompose()

    title = ""
    if soup.title and soup.title.string:
        title = _normalize_whitespace(soup.title.string)

    candidates = []
    for selector in ["main", "article", "[role='main']", ".content", "#content"]:
        candidates.extend(soup.select(selector))

    if candidates:
        main = max(candidates, key=lambda tag: len(tag.get_text(" ", strip=True)))
        text = main.get_text("\n", strip=True)
    else:
        text = soup.get_text("\n", strip=True)

    lines = []
    seen = set()
    for line in text.splitlines():
        clean = _normalize_whitespace(line)
        if len(clean) < 30:
            continue
        lower = clean.lower()
        if lower in seen:
            continue
        seen.add(lower)
        lines.append(clean)

    return title, _normalize_whitespace("\n".join(lines))


def _normalize_whitespace(text: str):
    return re.sub(r"\s+", " ", text).strip()


def chunk_text(text: str, max_chars: int = MAX_CHARS_PER_CHUNK):
    if len(text) <= max_chars:
        return [text]

    paragraphs = re.split(r"(?<=[.!?])\s+", text)
    chunks = []
    current = []
    current_len = 0

    for paragraph in paragraphs:
        if current_len + len(paragraph) > max_chars and current:
            chunks.append(" ".join(current))
            current = []
            current_len = 0

        current.append(paragraph)
        current_len += len(paragraph) + 1

    if current:
        chunks.append(" ".join(current))

    return chunks


def _llm_summarize(text: str, url: str, title: str, max_bullets: int):
    from config import llm, safe_invoke

    prompt = f"""
Summarize the webpage content concisely.

Rules:
- Use at most {max_bullets} bullets.
- Use at most {MAX_SUMMARY_WORDS} words total.
- Focus only on the main page content.
- Do not include navigation, cookie banners, ads, or unrelated boilerplate.
- If the page is about a product, policy, or technical topic, preserve concrete facts.

URL: {url}
Title: {title or "Unknown"}

Content:
{text}
"""

    response, error = safe_invoke(llm, prompt)
    if error:
        return None, error

    return _content_to_text(response.content), None


def _content_to_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(item["text"])
            else:
                parts.append(str(item))
        return "\n".join(parts)
    return str(content)


def _extractive_summary(text: str, max_bullets: int = MAX_BULLETS):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    good_sentences = [
        _normalize_whitespace(sentence)
        for sentence in sentences
        if 50 <= len(sentence) <= 260
    ]

    selected = good_sentences[:max_bullets]
    if not selected and text:
        selected = [_normalize_whitespace(text[:240])]

    return "\n".join(f"- {sentence}" for sentence in selected)


def _word_limit(text: str, max_words: int = MAX_SUMMARY_WORDS):
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(" ,;:") + "..."


def enforce_concise_summary(summary: str):
    lines = [line.strip() for line in summary.splitlines() if line.strip()]
    bullet_lines = [
        line if line.startswith(("-", "*")) else f"- {line}"
        for line in lines
    ]

    if not bullet_lines:
        return ""

    bullet_lines = bullet_lines[:MAX_BULLETS]
    concise = "\n".join(bullet_lines)
    return _word_limit(concise)


def summarize_chunks(chunks: Iterable[str], url: str, title: str):
    chunks = list(chunks)
    fallback_used = False
    chunk_summaries = []
    errors = []

    for chunk in chunks:
        summary, error = _llm_summarize(chunk, url, title, max_bullets=3)
        if error:
            fallback_used = True
            errors.append(error)
            summary = _extractive_summary(chunk, max_bullets=3)
        chunk_summaries.append(summary)

    merged = "\n".join(chunk_summaries)
    if len(chunks) > 1:
        final_summary, error = _llm_summarize(merged, url, title, max_bullets=MAX_BULLETS)
        if error:
            fallback_used = True
            errors.append(error)
            final_summary = _extractive_summary(merged)
    else:
        final_summary = merged

    return enforce_concise_summary(final_summary), fallback_used, "; ".join(errors) or None


def scrape_and_summarize(url: str):
    try:
        html = fetch_url(url)
        title, text = extract_main_text(html)
        if not text:
            raise ValueError("No readable page content found")

        chunks = chunk_text(text)
        summary, fallback_used, error = summarize_chunks(chunks, url, title)

        return ScrapeSummaryResult(
            url=url,
            title=title,
            summary=summary,
            source_word_count=len(text.split()),
            fallback_used=fallback_used,
            error=error,
        )
    except Exception as exc:
        return ScrapeSummaryResult(
            url=url,
            title="",
            summary="Unable to scrape and summarize this page safely.",
            source_word_count=0,
            fallback_used=True,
            error=f"{type(exc).__name__}: {exc}",
        )
