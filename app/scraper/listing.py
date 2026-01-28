import re
from typing import List, Tuple

import httpx
from bs4 import BeautifulSoup


def parse_listing(html: str) -> List[str]:
    soup = BeautifulSoup(html, "lxml")

    links = set()

    # AutoRia обычно даёт ссылки вида /auto_<brand>_<id>.html
    for a in soup.select("a[href]"):
        href = a.get("href", "")
        if not href:
            continue

        # приводим к абсолютным ссылкам
        if href.startswith("//"):
            href = "https:" + href

        if "auto.ria.com" not in href:
            continue

        if re.search(r"/auto_.*?\.html", href):
            links.add(href.split("?")[0])

    return list(links)


def fetch_listing_page(url: str, timeout: float = 30.0) -> Tuple[str, str]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "uk-UA,uk;q=0.9,ru;q=0.8,en;q=0.7",
    }
    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        r = client.get(url)
        r.raise_for_status()
        return r.text, str(r.url)


def make_page_url(base_url: str, page: int) -> str:
    """
    AutoRia обычно поддерживает параметр page=
    """
    if "?" in base_url:
        return f"{base_url}&page={page}"
    return f"{base_url}?page={page}"