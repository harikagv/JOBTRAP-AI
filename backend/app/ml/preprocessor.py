"""Text extraction, cleaning, and lexical feature preprocessing for JOBTRAP AI."""

from __future__ import annotations

import re
from typing import Dict, List
from bs4 import BeautifulSoup


URL_REGEX = re.compile(
    r"(?:https?://|www\.)[^\s<>\"'\]\)]+",
    re.IGNORECASE,
)

EMAIL_REGEX = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
)


def strip_html_safely(raw_text: str) -> str:
    """Safely extract visible text from HTML/EML fragments without executing scripts."""
    if not raw_text:
        return ""
    if "<" in raw_text and ">" in raw_text:
        soup = BeautifulSoup(raw_text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = soup.get_text(separator=" ")
    else:
        text = raw_text
    return normalize_whitespace(text)


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def clean_text_for_ml(text: str) -> str:
    """Lowercase and normalize text for TF-IDF feature extraction."""
    plain = strip_html_safely(text).lower()
    plain = re.sub(r"https?://\S+|www\.\S+", " url_token ", plain)
    plain = re.sub(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", " email_token ", plain)
    plain = re.sub(r"[^a-z0-9\s$₹€£%!?.,'-]", " ", plain)
    return normalize_whitespace(plain)


def extract_urls_from_text(text: str) -> List[str]:
    if not text:
        return []
    matches = URL_REGEX.findall(text)
    cleaned = []
    seen = set()
    for m in matches:
        url = m.rstrip(".,;:!?")
        if url not in seen:
            seen.add(url)
            cleaned.append(url)
    return cleaned


def extract_emails_from_text(text: str) -> List[str]:
    if not text:
        return []
    matches = EMAIL_REGEX.findall(text)
    seen = set()
    res = []
    for m in matches:
        low = m.lower()
        if low not in seen:
            seen.add(low)
            res.append(low)
    return res


def extract_lexical_stats(text: str) -> Dict[str, float]:
    """Extract interpretable surface/lexical signals from raw text."""
    raw = text or ""
    words = raw.split()
    alpha_chars = [c for c in raw if c.isalpha()]
    upper_chars = [c for c in alpha_chars if c.isupper()]
    exclamations = raw.count("!")
    return {
        "char_count": float(len(raw)),
        "word_count": float(len(words)),
        "exclamation_count": float(exclamations),
        "uppercase_ratio": round(len(upper_chars) / max(len(alpha_chars), 1), 4),
        "extracted_url_count": float(len(extract_urls_from_text(raw))),
        "extracted_email_count": float(len(extract_emails_from_text(raw))),
    }
