import re
from typing import Optional, Dict

import httpx
from bs4 import BeautifulSoup


def _to_int(text: str, max_digits: int = 12) -> Optional[int]:
    if not text:
        return None
    digits = re.sub(r"[^\d]", "", text)
    if not digits:
        return None
    if len(digits) > max_digits:
        return None
    return int(digits)


def _now_str() -> str:
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _extract_price_usd(soup: BeautifulSoup, text_all: str) -> int:
    selectors = [
        "[data-testid='price-usd']",
        ".price_value strong",
        ".price_value",
        ".price-container .price",
        ".ticket-price",
    ]

    for sel in selectors:
        node = soup.select_one(sel)
        if not node:
            continue
        txt = node.get_text(" ", strip=True)
        if "$" in txt:
            m = re.search(r"\$\s*([\d\s]{2,12})|([\d\s]{2,12})\s*\$", txt)
            if m:
                v = _to_int(m.group(1) or m.group(2))
                if v is not None and 100 <= v <= 2_000_000:
                    return v

    candidates = []
    for m in re.finditer(r"\$\s*([\d\s]{2,12})", text_all):
        v = _to_int(m.group(1))
        if v is not None and 100 <= v <= 2_000_000:
            candidates.append(v)

    for m in re.finditer(r"([\d\s]{2,12})\s*\$", text_all):
        v = _to_int(m.group(1))
        if v is not None and 100 <= v <= 2_000_000:
            candidates.append(v)

    return candidates[0] if candidates else 0


def parse_car_details(html: str, url: str) -> Dict:
    soup = BeautifulSoup(html, "lxml")
    text_all = soup.get_text(" ", strip=True)

    # title (лучше og:title)
    og_title = soup.select_one("meta[property='og:title']")
    if og_title and og_title.get("content"):
        title_text = og_title["content"].strip()
    else:
        h1 = soup.select_one("h1")
        title_text = h1.get_text(strip=True) if h1 else "Unknown"

    # price usd
    price_usd = _extract_price_usd(soup, text_all)

    # odometer
    odometer = 0
    m = re.search(r"(\d[\d\s]{0,8})\s*(тис\.?\s*км|км)", text_all, re.IGNORECASE)
    if m:
        val = _to_int(m.group(1))
        if val is not None:
            odometer = val * 1000 if "тис" in m.group(2).lower() else val

    # username
    username = None
    for sel in [".seller_info_name", ".seller_info_name a", ".seller_name", "[data-testid='seller-name']"]:
        node = soup.select_one(sel)
        if node:
            t = node.get_text(" ", strip=True)
            if t:
                username = t
                break

    # image_url (лучше og:image)
    image_url = None
    og_img = soup.select_one("meta[property='og:image']")
    if og_img and og_img.get("content"):
        image_url = og_img["content"].strip()
    else:
        img = soup.select_one("img[src]")
        if img:
            src = (img.get("src") or "").strip()
            image_url = src if src else None

    # images_count
    images_count = None
    m = re.search(r"(\d{1,3})\s*фото", text_all, re.IGNORECASE)
    if m:
        images_count = int(m.group(1))

    # VIN
    car_vin = None
    vin_node = soup.find(string=re.compile(r"VIN", re.IGNORECASE))
    if vin_node and hasattr(vin_node, "parent"):
        around = vin_node.parent.get_text(" ", strip=True)
        mvin = re.search(r"\b([A-HJ-NPR-Z0-9]{17})\b", around)
        if mvin:
            car_vin = mvin.group(1)

    # car_number
    car_number = None
    mnum = re.search(r"\b([A-ZА-ЯІЇЄ]{2}\s?\d{4}\s?[A-ZА-ЯІЇЄ]{2})\b", text_all)
    if mnum:
        car_number = mnum.group(1).replace(" ", "")

    return {
        "url": url,
        "title": title_text,
        "price_usd": price_usd,
        "odometer": odometer,
        "username": username,
        "phone_number": None,  # телефон чаще всего через JS/кнопку
        "image_url": image_url,
        "images_count": images_count,
        "car_number": car_number,
        "car_vin": car_vin,
        "datetime_found": _now_str(),
    }


def fetch_detail_page(url: str, timeout: float = 30.0) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "uk-UA,uk;q=0.9,ru;q=0.8,en;q=0.7",
    }
    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        r = client.get(url)
        r.raise_for_status()
        return r.text