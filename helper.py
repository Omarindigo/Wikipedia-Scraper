# helper.py

import re
from typing import Optional, Tuple, List

import requests
from bs4 import BeautifulSoup

WIKI_BASE = "https://en.wikipedia.org"
WIKI_API = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "ShinyA1WikipediaScraper/1.0"

WORD_RE = re.compile(r"[a-zA-Z']+")


def wiki_search_best_title(query: str) -> Optional[str]:
    params = {
        "action": "opensearch",
        "search": query.strip(),
        "limit": 1,
        "namespace": 0,
        "format": "json",
    }
    r = requests.get(
        WIKI_API,
        params=params,
        headers={"User-Agent": USER_AGENT},
        timeout=15,
    )
    r.raise_for_status()
    data = r.json()
    titles = data[1] if len(data) > 1 else []
    return titles[0] if titles else None


def title_to_url(title: str) -> str:
    slug = title.replace(" ", "_")
    return f"{WIKI_BASE}/wiki/{slug}"


def fetch_html(url: str) -> str:
    r = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=20,
    )
    r.raise_for_status()
    return r.text


def extract_title_and_body(
    url: str, max_paragraphs: int = 12
) -> Tuple[str, str, BeautifulSoup]:

    html = fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    # Page title
    h1 = soup.find("h1", id="firstHeading")
    title = h1.get_text(strip=True) if h1 else "Unknown Title"

    # Main article content container
    content = soup.select_one("#mw-content-text .mw-parser-output")

    paragraphs: List[str] = []

    if content:
        for p in content.find_all("p"):
            txt = p.get_text(" ", strip=True)
            if not txt:
                continue
            paragraphs.append(txt)

            if len(paragraphs) >= max_paragraphs:
                break

    body = "\n\n".join(paragraphs).strip()

    return title, body, soup


def tokenize(text: str) -> List[str]:
    text = text.lower()
    tokens = WORD_RE.findall(text)
    return [t for t in tokens if len(t) > 2]
