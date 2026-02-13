from __future__ import annotations

from typing import Any, Dict, List

from bs4 import BeautifulSoup

from scraper.config import TargetExtractConfig


def extract_basic(html: str, extract_cfg: TargetExtractConfig) -> Dict[str, Any]:
    soup = BeautifulSoup(html or "", "lxml")

    title = None
    title_el = soup.select_one(extract_cfg.title_selector)
    if title_el:
        title = (title_el.get_text() or "").strip() or None

    links: List[str] = []
    for a in soup.select(extract_cfg.links_selector):
        href = a.get(extract_cfg.links_attribute)
        if not href:
            continue
        href = str(href).strip()
        if href:
            links.append(href)

    return {
        "title": title,
        "links": links,
        "links_count": len(links),
    }
